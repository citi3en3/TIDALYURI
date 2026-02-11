"""Generate a modern, flat squircle .ico for TidalDownloader"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

# Setup paths
out = Path(__file__).parent.parent / 'resources'
out.mkdir(exist_ok=True)
icon_path = out / 'icon.ico'

# Config
SIZE = 512
BG_COLOR = (24, 24, 28)      # Dark text/slate
ACCENT = (0, 255, 255)       # Cyan
WHITE = (255, 255, 255)

def create_modern_icon():
    # 1. Base canvas
    print("Generating modern icon...")
    
    # Create gradient background
    base = Image.new('RGBA', (SIZE, SIZE), (0,0,0,0))
    
    # Draw Squircle Mask
    mask = Image.new('L', (SIZE, SIZE), 0)
    m_draw = ImageDraw.Draw(mask)
    r = SIZE // 4.5 # Corner radius
    m_draw.rounded_rectangle((0, 0, SIZE, SIZE), radius=r, fill=255)
    
    # Create Fill
    bg = Image.new('RGBA', (SIZE, SIZE), BG_COLOR)
    
    # Compose
    base.paste(bg, (0,0), mask=mask)
    
    # 2. Draw Symbol (Modern Download Arrow)
    d = ImageDraw.Draw(base)
    
    cx, cy = SIZE // 2, SIZE // 2
    
    # Dimensions
    arrow_w = int(SIZE * 0.28)
    arrow_h = int(SIZE * 0.40)
    thickness = int(SIZE * 0.12)
    
    # Draw arrow pointing down
    # Stem
    sx0 = cx - thickness//2
    sx1 = cx + thickness//2
    sy0 = cy - arrow_h//2 - 20
    sy1 = cy + 20
    
    d.rectangle((sx0, sy0, sx1, sy1), fill=ACCENT)
    
    # Head (Triangle)
    head_w = arrow_w * 1.6
    hy0 = sy1
    hy1 = sy1 + (head_w * 0.6)
    
    head_pts = [
        (cx - head_w//2, hy0),
        (cx + head_w//2, hy0),
        (cx, hy1)
    ]
    d.polygon(head_pts, fill=ACCENT)
    
    # 3. Save
    # High quality resizing
    sizes = [(256,256), (128,128), (64,64), (48,48), (32,32), (16,16)]
    base.save(icon_path, format='ICO', sizes=sizes)
    print(f"Success! Modern icon saved to: {icon_path}")

if __name__ == '__main__':
    create_modern_icon()
