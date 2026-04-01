from http.server import HTTPServer, SimpleHTTPRequestHandler
import requests
import os
import json

PORT = 8888
BRIDGE_URL = "http://127.0.0.1:7777/api/multi-chat"

# BASE_DIR FIX
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class NexusProxyHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        # Explicit Route Handlers
        if self.path == "/" or self.path == "/mobile" or self.path == "/NEXUS_MOBILE_WEB.html":
             # Force serve the Mobile App File
             app_file = os.path.join(BASE_DIR, "NEXUS_MOBILE_WEB.html")
             try:
                 with open(app_file, 'rb') as f:
                     content = f.read()
                 self.send_response(200)
                 self.send_header("Content-type", "text/html")
                 self.end_headers()
                 self.wfile.write(content)
                 return
             except Exception as e:
                 print(f"ERROR READING APP {app_file}: {e}")
                 self.send_error(500, f"App Read Error: {e}")
                 return

        elif self.path == "/manifest.json":
             fpath = os.path.join(BASE_DIR, "manifest.json")
             try:
                 with open(fpath, 'rb') as f: content = f.read()
                 self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(content); return
             except: self.send_error(404)
        
        elif self.path == "/nexus_icon.png":
             fpath = os.path.join(BASE_DIR, "nexus_icon.png")
             try:
                 with open(fpath, 'rb') as f: content = f.read()
                 self.send_response(200); self.send_header("Content-type", "image/png"); self.end_headers(); self.wfile.write(content); return
             except: self.send_error(404)
             
        elif self.path == "/qr":
             # Use Absolute Path to prevent 500 Error
             qr_file = os.path.join(BASE_DIR, "NEXUS_QR_DISPLAY.html")
             try:
                 with open(qr_file, 'rb') as f:
                     content = f.read()
                 self.send_response(200)
                 self.send_header("Content-type", "text/html")
                 self.end_headers()
                 self.wfile.write(content)
                 return
             except Exception as e:
                 print(f"ERROR READING {qr_file}: {e}")
                 self.send_error(500, f"QR File Read Error: {e}")
                 return

        return SimpleHTTPRequestHandler.do_GET(self)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_POST(self):
        # Capture any POST to the root or v1 and forward to Bridge
        length = int(self.headers.get('content-length'))
        field_data = self.rfile.read(length)
        
        try:
            # Parse Mobile Request
            mobile_req = json.loads(field_data)
            
            # Construct Bridge Payload (Standardizing Mobile Input)
            # Mobile sends OpenAI format usually, we need to adapt to Bridge
            user_content = ""
            if 'messages' in mobile_req:
                user_content = mobile_req['messages'][-1]['content']
            else:
                user_content = mobile_req.get('content', '')

            bridge_payload = {
                "target": "NEXUS", # Mobile talks to Core by default
                "message": user_content,
                "protocol": "MOBILE_SECURE_LINK"
            }
            
            print(f"DEBUG: Forwarding Mobile Request to Bridge: {user_content[:50]}...")
            
            # Forward to Bridge (Streamed Response handled as buffer for now for simplicity on mobile v1)
            resp = requests.post(
                BRIDGE_URL, 
                json=bridge_payload,
                headers={"Content-Type": "application/json"},
                stream=True, 
                timeout=120,
                proxies={"http": None, "https": None} # Bypass System Proxy
            )
            
            # WE MUST CONVERT THE BRIDGE'S SSE STREAM BACK TO A STATIC JSON FOR THE MOBILE APP
            # (Since the mobile app expects a standard OpenAI-style JSON response currently)
            
            full_text = ""
            for line in resp.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    if decoded.startswith("data: "):
                        data_str = decoded[6:]
                        if data_str == "[DONE]": break
                        try:
                            chunk = json.loads(data_str)
                            # Bridge sends {token: "x"} or {choices...}
                            if 'token' in chunk:
                                full_text += chunk['token']
                            elif 'choices' in chunk:
                                full_text += chunk['choices'][0]['delta']['content']
                        except: pass
            
            # Debug
            print(f"DEBUG: Bridge Replied ({len(full_text)} chars)")
            
            # Construct Mock OpenAI Response for Mobile App Compatibility
            mock_openai_response = {
                "choices": [
                    {
                        "message": {
                            "content": full_text
                        }
                    }
                ]
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(json.dumps(mock_openai_response).encode('utf-8'))
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"CRITICAL BRIDGE ERROR: {e}")
            self.send_error(502, f"Bridge Connect Failed: {e}")
        else:
            self.send_error(404, "Unknown Endpoint")

print(f"NEXUS MOBILE HOST ONLINE: Port {PORT}")
print(f"Serving UI + Proxying Bridge ({BRIDGE_URL})")

server = HTTPServer(('0.0.0.0', PORT), NexusProxyHandler)
server.serve_forever()
