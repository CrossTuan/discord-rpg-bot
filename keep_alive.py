"""
Keep-Alive Web Server
Prevents bot from sleeping on free hosting platforms like Render
"""
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return """
    <html>
        <head><title>Discord RPG Bot</title></head>
        <body style="font-family: Arial; padding: 40px; background: #2c2f33; color: white;">
            <h1>🎮 Discord RPG Bot is Online!</h1>
            <p>The bot is currently running and responding to commands.</p>
            <p>Status: <span style="color: #43b581; font-weight: bold;">ACTIVE</span></p>
        </body>
    </html>
    """

@app.route('/health')
def health():
    return {'status': 'ok', 'message': 'Bot is running'}

def run():
    """Run Flask app on port 8080"""
    app.run(host='0.0.0.0', port=8080, debug=False)

def keep_alive():
    """Start the keep-alive web server in a background thread"""
    t = Thread(target=run, daemon=True)
    t.start()
    print("Keep-alive server started on port 8080")
