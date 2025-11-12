from http.server import BaseHTTPRequestHandler
import json
import os

# Simple Telegram bot without external dependencies
class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
    
    def send_message(self, chat_id, text):
        import urllib.request
        import urllib.parse
        
        url = f"{self.base_url}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': text
        }
        
        data = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=data, method='POST')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')
        
        try:
            with urllib.request.urlopen(req) as response:
                return response.read().decode()
        except Exception as e:
            print(f"Error sending message: {e}")
            return None

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle health checks"""
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"Telegram Bot is running on Vercel!")
    
    def do_POST(self):
        """Handle Telegram webhook updates"""
        try:
            # Get the bot token from environment variable
            BOT_TOKEN = os.environ.get("BOT_TOKEN")
            if not BOT_TOKEN:
                print("Error: BOT_TOKEN environment variable not set")
                self.send_response(500)
                self.end_headers()
                return
            
            bot = TelegramBot(BOT_TOKEN)
            
            # Read the incoming data
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            if not post_data:
                self.send_response(400)
                self.end_headers()
                return
            
            # Parse the update
            update = json.loads(post_data)
            print(f"Received update: {json.dumps(update, indent=2)}")
            
            # Extract message info
            message = update.get('message', {})
            chat_id = message.get('chat', {}).get('id')
            text = message.get('text', '')
            
            if chat_id and text:
                # Handle different commands
                if text.startswith('/start'):
                    response_text = "🤖 Hello! I'm a Python bot hosted on Vercel!\n\nSend me any message and I'll echo it back."
                elif text.startswith('/help'):
                    response_text = "Available commands:\n/start - Start the bot\n/help - Show this help\nOr just send any message!"
                else:
                    response_text = f"Echo: {text}"
                
                # Send response
                bot.send_message(chat_id, response_text)
                print(f"Sent response to chat {chat_id}: {response_text}")
            
            # Send OK response to Telegram
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'OK')
            
        except Exception as e:
            print(f"Error processing update: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b'Error')

# Vercel serverless function handler
def main(request, response):
    handler = Handler(request, response, {})
    if request.method == 'GET':
        handler.do_GET()
    elif request.method == 'POST':
        handler.do_POST()
    else:
        handler.send_response(405)
        handler.end_headers()
