from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    """Create a simple icon for the application."""
    # Create a new image with a white background
    size = (256, 256)
    image = Image.new('RGBA', size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    
    # Draw a blue circle
    circle_color = (52, 152, 219)  # #3498db
    draw.ellipse([20, 20, 236, 236], fill=circle_color)
    
    # Draw a white "N" in the center
    try:
        font = ImageFont.truetype("arial.ttf", 120)
    except:
        font = ImageFont.load_default()
    
    text = "N"
    text_color = (255, 255, 255)
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2
    draw.text((x, y), text, font=font, fill=text_color)
    
    # Save the image as ICO
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')
    image.save(icon_path, format='ICO')
    
    print(f"Icon created at: {icon_path}")

if __name__ == '__main__':
    create_icon() 