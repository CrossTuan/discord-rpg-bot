"""
Image caching system to load images as Discord attachments
"""
import os
import discord
from io import BytesIO

class ImageCache:
    def __init__(self):
        self.cache = {}
        self.img_dir = os.path.join(os.path.dirname(__file__), 'img', 'character avatar')
    
    def get_image_file(self, filename: str) -> discord.File | None:
        """
        Load an image file and return it as a Discord File object
        Caches the file data to avoid repeated disk reads
        """
        if filename in self.cache:
            file_obj = BytesIO(self.cache[filename])
            file_obj.seek(0)
            return discord.File(file_obj, filename=filename)
        
        file_path = os.path.join(self.img_dir, filename)
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'rb') as f:
                file_data = f.read()
                self.cache[filename] = file_data
                file_obj = BytesIO(file_data)
                file_obj.seek(0)
                return discord.File(file_obj, filename=filename)
        except Exception as e:
            print(f"Error loading image {filename}: {e}")
            return None

# Global image cache instance
image_cache = ImageCache()
