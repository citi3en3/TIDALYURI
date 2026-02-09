"""Generate a modern multi-resolution .ico for TidalDownloader

Saves: resources/icon.ico
Requires: pillow (PIL)

Usage:
    python scripts/generate_icon.py
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

out = Path(__file__).parent.parent / 'resources'
out.mkdir(exist_ok=True)
icon_path = out / 'icon.ico'

# Parameters
base_size = 512
bg_color1 = (18, 118, 212)
bg_color2 = (38, 98, 172)
accent = (255, 205, 0)

# Helper: linear gradient
def linear_gradient(size, c1, c2, horizontal=False):
    w, h = size
    base = Image.new('RGBA', size, c1)
    top = Image.new('RGBA', size, c2)
    mask = Image.new('L', size)
    for y in range(h):
        t = y / (h - 1) if not horizontal else 0
        if horizontal:
            t = 0
        v = int(255 * t)
        mask.putpixel((0, y), v)
    mask = mask.resize(size)
    return Image.composite(top, base, mask)

# Create background with radial-ish gradient using blur
bg = Image.new('RGBA', (base_size, base_size), bg_color1 + (255,))
d = ImageDraw.Draw(bg)
# bright center
center = Image.new('RGBA', (base_size, base_size), (0,0,0,0))
dc = ImageDraw.Draw(center)
for r, alpha in [(220, 40), (140, 80), (70, 140)]:
    dc.ellipse(((base_size//2 - r, base_size//2 - r, base_size//2 + r, base_size//2 + r)), fill=(255,255,255,alpha))
center = center.filter(ImageFilter.GaussianBlur(30))
bg = Image.alpha_composite(bg, center)
# tint overlay
overlay = Image.new('RGBA', (base_size, base_size), (0,0,0,80))
bg = Image.alpha_composite(bg, overlay)

# Rounded square plate
plate = Image.new('RGBA', (base_size, base_size), (0,0,0,0))
pd = ImageDraw.Draw(plate)
corner = 64
pd.rounded_rectangle((36,36,base_size-36,base_size-36), radius=corner, fill=(40,40,60,200))
plate = plate.filter(ImageFilter.GaussianBlur(0))
bg = Image.alpha_composite(bg, plate)

# Disc element (vinyl-like)
disc = Image.new('RGBA', (base_size, base_size), (0,0,0,0))
dd = ImageDraw.Draw(disc)
r = base_size*0.32
cx = cy = base_size//2 - 18
for i in range(8):
    shade = 20 + i*8
    dd.ellipse((cx-r+i*6, cy-r+i*6, cx+r-i*6, cy+r-i*6), outline=(shade,shade,shade,150))
# center hole
dd.ellipse((cx-22, cy-22, cx+22, cy+22), fill=(30,30,40,220))
disc = disc.filter(ImageFilter.GaussianBlur(1))
bg = Image.alpha_composite(bg, disc)

# Add stylized TD letters
draw = ImageDraw.Draw(bg)
try:
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 200)
except Exception:
    try:
        font = ImageFont.truetype('arialbd.ttf', 200)
    except Exception:
        font = ImageFont.load_default()
text = "TD"
# compute size
try:
    bbox = draw.textbbox((0,0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
except AttributeError:
    try:
        w, h = font.getsize(text)
    except Exception:
        w, h = draw.textsize(text, font=font)

# subtle drop shadow
x = (base_size - w)//2 + 8
y = (base_size - h)//2 + 6
draw.text((x, y), text, font=font, fill=(0,0,0,160))
# main text
draw.text(((base_size - w)//2, (base_size - h)//2), text, font=font, fill=(255,255,255,255))

# small accent arc
ad = ImageDraw.Draw(bg)
ad.pieslice((base_size*0.62, base_size*0.18, base_size*0.92, base_size*0.48), 120, 200, fill=accent+(160,))

# final touch: tiny gloss
gloss = Image.new('RGBA', (base_size, base_size), (255,255,255,0))
g = ImageDraw.Draw(gloss)
g.pieslice((48, 32, base_size-48, base_size//1.6), 200, 340, fill=(255,255,255,30))
gloss = gloss.filter(ImageFilter.GaussianBlur(4))
bg = Image.alpha_composite(bg, gloss)

# Save multi-size ICO
sizes = [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]
resized = [bg.resize(s, Image.LANCZOS) for s in sizes]
resized[0].save(str(icon_path), format='ICO', sizes=sizes)
print(f"Wrote {icon_path}")