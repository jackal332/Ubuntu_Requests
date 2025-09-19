"""
Ubuntu Image Fetcher
A tool for mindfully collecting images from the web
Inspired by the Ubuntu philosophy: "I am because we are"
"""

import requests
import os
import hashlib
from urllib.parse import urlparse
from datetime import datetime
import mimetypes

def calculate_file_hash(file_path):
    """Calculate MD5 hash of a file to check for duplicates"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return None

def is_valid_image(content_type, content):
    """Validate if the response contains a valid image"""
    valid_image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/webp']
    
    if content_type not in valid_image_types:
        return False
        
    # Basic check for image content (first few bytes)
    if len(content) < 12:
        return False
        
    # Check for common image file signatures
    if content.startswith(b'\xFF\xD8\xFF'):  # JPEG
        return True
    elif content.startswith(b'\x89PNG\r\n\x1a\n'):  # PNG
        return True
    elif content.startswith(b'GIF87a') or content.startswith(b'GIF89a'):  # GIF
        return True
    elif content.startswith(b'BM'):  # BMP
        return True
    elif content.startswith(b'RIFF') and content[8:12] == b'WEBP':  # WEBP
        return True
        
    return False

def get_filename_from_url(url, content_type):
    """Extract filename from URL or generate one based on content type"""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    if not filename:
        # Generate filename based on current timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Get extension from content type
        ext = mimetypes.guess_extension(content_type)
        if not ext:
            ext = '.jpg'  # Default extension
            
        filename = f"ubuntu_image_{timestamp}{ext}"
    else:
        # Ensure filename has proper extension
        _, ext = os.path.splitext(filename)
        if not ext:
            ext = mimetypes.guess_extension(content_type) or '.jpg'
            filename += ext
            
    return filename

def fetch_image(url):
    """Fetch an image from the given URL with proper error handling"""
    print(f"\nAttempting to fetch: {url}")
    
    # Set headers to mimic a browser request
    headers = {
        'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Community Image Collection Tool)'
    }
    
    try:
        # Make the request with timeout
        response = requests.get(url, headers=headers, timeout=15, stream=True)
        response.raise_for_status()
        
        # Check content type
        content_type = response.headers.get('Content-Type', '').split(';')[0]
        content_length = response.headers.get('Content-Length')
        
        # Security check: limit file size to 10MB
        if content_length and int(content_length) > 10 * 1024 * 1024:
            raise ValueError("File size exceeds 10MB limit")
            
        # Read the content
        content = response.content
        
        # Validate it's actually an image
        if not is_valid_image(content_type, content):
            raise ValueError("URL does not point to a valid image")
            
        return content, content_type
        
    except requests.exceptions.RequestException as e:
        raise Exception(f"Network error: {str(e)}")
    except Exception as e:
        raise Exception(f"Error fetching image: {str(e)}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web")
    print("In the spirit of Ubuntu: 'I am because we are'\n")
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Track downloaded files to avoid duplicates
    downloaded_hashes = set()
    
    # Check existing files for duplicates
    for existing_file in os.listdir("Fetched_Images"):
        file_path = os.path.join("Fetched_Images", existing_file)
        if os.path.isfile(file_path):
            file_hash = calculate_file_hash(file_path)
            if file_hash:
                downloaded_hashes.add(file_hash)
    
    while True:
        # Get URL from user
        url = input("\nPlease enter the image URL (or 'quit' to exit): ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            break
            
        if not url:
            print("Please enter a valid URL.")
            continue
            
        try:
            # Fetch the image
            image_content, content_type = fetch_image(url)
            
            # Calculate hash to check for duplicates
            content_hash = hashlib.md5(image_content).hexdigest()
            
            if content_hash in downloaded_hashes:
                print("✗ This image has already been downloaded (duplicate content)")
                continue
                
            # Get appropriate filename
            filename = get_filename_from_url(url, content_type)
            filepath = os.path.join("Fetched_Images", filename)
            
            # Handle filename conflicts
            counter = 1
            base_name, ext = os.path.splitext(filename)
            while os.path.exists(filepath):
                filename = f"{base_name}_{counter}{ext}"
                filepath = os.path.join("Fetched_Images", filename)
                counter += 1
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(image_content)
                
            # Add to downloaded hashes
            downloaded_hashes.add(content_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            
    print("\nConnection strengthened. Community enriched.")
    print("Thank you for using the Ubuntu Image Fetcher.")

if __name__ == "__main__":
    main()
