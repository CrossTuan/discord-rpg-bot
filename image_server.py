from flask import Flask, send_file
import os
import threading
from io import BytesIO
from PIL import Image

app = Flask(__name__)

# Get the absolute path to the img directory
IMG_DIR = os.path.join(os.path.dirname(__file__), 'img')

@app.route('/img/character avatar/<filename>')
def serve_character_image(filename):
    """Serve character avatar images from the img/character avatar directory"""
    try:
        file_path = os.path.join(IMG_DIR, 'character avatar', filename)
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='image/png')
        return {'error': 'File not found'}, 404
    except Exception as e:
        print(f"Error serving image {filename}: {e}")
        return {'error': str(e)}, 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return {'status': 'ok'}

def start_server():
    """Start the Flask server in a background thread"""
    try:
        # Run on 0.0.0.0 to be accessible from Discord
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False, threaded=True)
    except Exception as e:
        print(f"Error starting Flask server: {e}")

def run_image_server():
    """Run the image server in a separate thread"""
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    print("Image server started on http://localhost:5000")

if __name__ == '__main__':
    start_server()

