import http.server
import socketserver
import json
import urllib.request
import re
import subprocess
import sys
import threading

# Global variable for the token
APPLE_MUSIC_TOKEN = None
# Port for the HTTP server
PORT = 8080

def fetch_apple_music_token():
    url = "https://music.apple.com/assets/index~fec21cefd7.js"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        content = response.read().decode('utf-8')
        match = re.search(r'const ka="(.*?)"', content)
        if match:
            return match.group(1)
        else:
            return None
            #put a token that we know works here just in case, later tho


class TokenHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({
            "token": APPLE_MUSIC_TOKEN
        }).encode('utf-8'))

def start_server():
    global APPLE_MUSIC_TOKEN
    APPLE_MUSIC_TOKEN = fetch_apple_music_token()
    
    # Start the HTTP server in a daemon thread so it runs in the background
    httpd = socketserver.TCPServer(("", PORT), TokenHandler)
    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()
    
    # Forward any arguments (like from the .desktop file) to flatpak
    cmd = ["flatpak", "run", "sh.cider.Cider"] + sys.argv[1:]
    
    # Run Cider and block the main thread until it exits
    subprocess.run(cmd)
    
    # When Cider exits, shut down the server
    httpd.shutdown()

if __name__ == "__main__":
    start_server()
