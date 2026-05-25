import base64
from pathlib import Path
from PIL import Image
import io

def load_image(image_path: str) -> tuple[str, str]:
    """Load an image and convert it to base64 for the API."""
    path = Path(image_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    # Check it's a valid image type
    valid_extensions = ['.jpg', '.jpeg', '.png', '.webp']
    if path.suffix.lower() not in valid_extensions:
        raise ValueError(f"Invalid image type. Use: {valid_extensions}")
    
    # Resize image to save API costs
    with Image.open(path) as img:
        img.thumbnail((1024, 1024))
        buffer = io.BytesIO()
        fmt = "JPEG" if path.suffix.lower() in ['.jpg', '.jpeg'] else "PNG"
        img.save(buffer, format=fmt)
        image_data = base64.standard_b64encode(buffer.getvalue()).decode('utf-8')
    
    # Set media type
    media_type = "image/jpeg" if fmt == "JPEG" else "image/png"
    
    return image_data, media_type


def format_result(result: dict) -> str:
    """Format the identification result for display."""
    return f"""
    ╔══════════════════════════════════════╗
    
    🦅 Species    : {result.get('species', 'Unknown')}
    📋 Category   : {result.get('category', 'Unknown')}
    🌍 Habitat    : {result.get('habitat', 'Unknown')}
    📊 Confidence : {result.get('confidence', 'Unknown')}
    
    📖 Fun Fact:
    {result.get('fun_fact', 'No fact available')}
    
    ╚══════════════════════════════════════╝
    """