# FIXED VERSION - Adds streaming support to match web client expectations
# This adds the missing streaming endpoint

import time
from flask import Response, stream_with_context

# Add this new streaming endpoint AFTER the existing chat() function
@app.route('/api/multi-chat-stream', methods=['POST'])
def chat_stream():
    """Streaming version that the web client actually needs"""
    try:
        data = request.json
        target = data.get('target', 'NEXUS').upper()
        raw_message = data.get('message', '')
        
        def generate():
            try:
                # Build payload (reuse existing translator logic)
                eternal_packet = translator.translate_inbound(raw_message, target)
                
                payload = {
                    "model": "phi-3-mini-4k-instruct-q4.gguf",
                    "messages": [
                        { "role": "system", "content": f"You are {target}. Respond directly to the user." },
                        { "role": "user", "content": raw_message }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1024
                }
                
                req = urllib.request.Request(
                    LM_STUDIO_URL,
                    data=json.dumps(payload).encode('utf-8'),
                    headers={'Content-Type': 'application/json'}
                )
                
                with urllib.request.urlopen(req, timeout=60) as r:
                    if r.status == 200:
                        response_data = json.load(r)
                        ai_text = response_data['choices'][0]['message']['content']
                        
                        # Stream word by word
                        words = ai_text.split(' ')
                        for word in words:
                            yield f"data: {json.dumps({'token': word + ' '})}\\n\\n"
                            time.sleep(0.01)
                        
                        yield f"data: {json.dumps({'status': 'complete'})}\\n\\n"
                    else:
                        yield f"data: {json.dumps({'error': 'Brain error'})}\\n\\n"
                        
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\\n\\n"
        
        return Response(stream_with_context(generate()), mimetype='text/event-stream')
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

print("✓ Streaming endpoint added at /api/multi-chat-stream")
