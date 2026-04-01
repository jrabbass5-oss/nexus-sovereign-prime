#!/usr/bin/env python3
"""
BURNING BUSH BRIDGE
Connects the Communication Backbone to the Burning Bush Divine Swarm.
Acts as a bidirectional gateway:
  Backbone -> Bridge -> WebSocket -> Burning Bush
  Burning Bush -> WebSocket -> Bridge -> Backbone
"""

import asyncio
import json
import logging
import websockets
import threading
from typing import Dict, Any, Optional

# Import Communication Backbone
from COMMUNICATION_BACKBONE import get_backbone, MessageEnvelope

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("BurningBushBridge")

# Configuration
BURNING_BUSH_WS_URL = "ws://localhost:8001/ws/divine"
BURNING_BUSH_API_URL = "http://localhost:8001"
BRIDGE_ID = "burning_bush_bridge_v1"

class BurningBushBridge:
    def __init__(self):
        self.backbone = get_backbone()
        self.ws_connection = None
        self.running = False
        self.loop = None
        
    def start(self):
        """Start the bridge"""
        logger.info("Initializing Burning Bush Bridge...")
        
        # Initialize Backbone connection
        if not self.backbone.connected:
            self.backbone.initialize()
            
        # Register Backbone handlers
        self.backbone.register_message_handler(self.handle_backbone_message)
        logger.info("Registered with Communication Backbone")
        
        # Start AsyncIO loop for WebSocket
        self.running = True
        self.ws_thread = threading.Thread(target=self._run_async_loop, daemon=True)
        self.ws_thread.start()
        
        logger.info("Bridge Service Started")
        
        try:
            while self.running:
                asyncio.run(asyncio.sleep(1))
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop the bridge"""
        logger.info("Stopping bridge...")
        self.running = False

    def _run_async_loop(self):
        """Run the main async loop for WebSocket"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.connect_to_burning_bush())

    async def connect_to_burning_bush(self):
        """Manage WebSocket connection to Burning Bush"""
        logger.info(f"Connecting to Burning Bush at {BURNING_BUSH_WS_URL}...")
        
        while self.running:
            try:
                async with websockets.connect(BURNING_BUSH_WS_URL) as websocket:
                    self.ws_connection = websocket
                    logger.info("🔥 Connected to Burning Bush Divine Swarm")
                    
                    # Connection handshake/greeting
                    await websocket.send(json.dumps({
                        "type": "bridge_connect",
                        "sender": BRIDGE_ID
                    }))
                    
                    # Listen for messages
                    async for message in websocket:
                        await self.handle_websocket_message(message)
                        
            except ConnectionRefusedError:
                logger.warning("Connection refused. Burning Bush API might be down. Retrying in 5s...")
                await asyncio.sleep(5)
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await asyncio.sleep(5)
            finally:
                self.ws_connection = None
                logger.info("Disconnected from Burning Bush")

    def handle_backbone_message(self, message: MessageEnvelope):
        """Handle incoming message from Communication Backbone"""
        # We only care about messages intended for 'burning_bush' or 'swarm'
        if message.receiver not in ["burning_bush", "swarm", "divine"]:
            return

        logger.info(f"📨 Bridging message {message.id} to Burning Bush")
        
        # Determine proper type for GUI
        msg_type = "response"  # Default to response for GUI compatibility
        if message.message_type == "chat":
            msg_type = "chat"
        
        # Extract content cleanly
        content = message.payload
        if isinstance(content, dict):
            content = content.get("content") or content.get("message") or content.get("divine_content") or str(content)
        
        # Translate to Burning Bush format
        divine_payload = {
            "type": msg_type,
            "content": content,
            "sender": message.sender,
            "backbone_id": message.id,
            "agent": message.sender.capitalize() # Helper for GUI
        }
        
        # Send to WebSocket (thread-safe)
        if self.ws_connection and self.loop:
            asyncio.run_coroutine_threadsafe(
                self.send_to_websocket(divine_payload), 
                self.loop
            )
        else:
            logger.warning("Cannot bridge message: WebSocket not connected")

    async def handle_websocket_message(self, raw_message: str):
        """Handle incoming message from Burning Bush WebSocket"""
        try:
            data = json.loads(raw_message)
            logger.info(f"🔥 Received from Burning Bush: {data.get('type')}")
            
            # Translate to Backbone format
            # Use 'target' field if present, otherwise default to 'swarm'
            receiver = data.get("target", "swarm")
            
            payload = {
                "divine_content": data.get("content", ""),
                "source": "burning_bush_gui"
            }
            
            self.backbone.send_message(
                sender="burning_bush",
                receiver=receiver,
                message_type="response",
                payload=payload,
                priority="high"
            )
            
        except json.JSONDecodeError:
            logger.error("Failed to decode Burning Bush message")

    async def send_to_websocket(self, data: Dict):
        """Send data to WebSocket"""
        if self.ws_connection:
            await self.ws_connection.send(json.dumps(data))
            logger.info("Sent to Burning Bush")

if __name__ == "__main__":
    bridge = BurningBushBridge()
    bridge.start()
