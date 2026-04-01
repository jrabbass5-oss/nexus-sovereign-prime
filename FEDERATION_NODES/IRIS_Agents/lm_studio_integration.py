"""
LM Studio Integration Module for SAGE/EZRA
Provides local model inference with fallback support
"""

import requests
import json
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class LMStudioClient:
    """Client for LM Studio local model API"""
    
    def __init__(self, base_url: str = "http://localhost:1234/v1", timeout: int = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.is_available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """Check if LM Studio server is running"""
        try:
            response = requests.get(
                f"{self.base_url}/models",
                timeout=2
            )
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"LM Studio not available: {e}")
            return False
    
    def chat_completion(self, messages: list, model: str = "local-model", 
                       max_tokens: int = 2048, temperature: float = 0.7) -> Optional[Dict]:
        """Get chat completion from local model"""
        if not self.is_available:
            logger.warning("LM Studio not available, using fallback")
            return None
        
        try:
            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"LM Studio error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"LM Studio request failed: {e}")
            return None
    
    def list_models(self) -> list:
        """List available models in LM Studio"""
        if not self.is_available:
            return []
        
        try:
            response = requests.get(
                f"{self.base_url}/models",
                timeout=5
            )
            if response.status_code == 200:
                return response.json().get("data", [])
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
        
        return []


class LocalModelFallback:
    """Fallback system for local models"""
    
    def __init__(self):
        self.lm_studio = LMStudioClient()
        self.cache = {}
    
    def get_response(self, message: str, use_local: bool = True) -> str:
        """Get response with fallback chain"""
        
        # Try local model first if enabled
        if use_local and self.lm_studio.is_available:
            logger.info("Using LM Studio local model")
            result = self.lm_studio.chat_completion(
                messages=[{"role": "user", "content": message}]
            )
            if result:
                return result["choices"][0]["message"]["content"]
        
        # Fallback to cache
        if message in self.cache:
            logger.info("Using cached response")
            return self.cache[message]
        
        # Final fallback
        return "I'm unable to process this request at the moment."


# Initialize global client
local_model_client = LocalModelFallback()
