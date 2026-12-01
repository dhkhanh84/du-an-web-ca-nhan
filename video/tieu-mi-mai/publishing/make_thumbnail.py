# YouTube thumbnail "Tiểu mi mái": photo (sharp, right) over a blurred copy of itself, headline on the left.
#   python3 -I publishing/make_thumbnail.py
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1280, 720
photo = Image.open('publishing/photo-tieu-mi-mai.jpg').convert('RGB')
# background: photo scaled to cover the canvas, heavy blur, darker
s = max(W / photo.width, H / photo.height)
bg = photo.resize((round(photo.width * s), round(photo.height * s)), Image.LANCZOS)
bg = bg.crop((0, 40, W, 40 + H)).filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Brightness(bg).enhance(0.62)
# sharp photo scaled to full height, pinned to the right, left edge feathered into the background
fh = H; fw = round(photo.width * fh / photo.height)
fg = photo.resize((fw, fh), Image.LANCZOS)
fg = ImageEnhance.Contrast(ImageEnhance.Color(fg).enhance(1.12)).enhance(1.05)
x0 = W - fw
mask = np.ones((fh, fw)); feather = 150
mask[:, :feather] = np.linspace(0, 1, feather)[None, :]
canvas = bg.convert('RGBA')
canvas.paste(fg, (x0, 0), Image.fromarray((mask * 255).astype(np.uint8)))
# soft dark vignette on the left so the headline reads on any background
shade = np.zeros((H, W), np.float32)
shade[:, :720] = np.linspace(0.55, 0, 720)[None, :]
sh = Image.new('RGBA', (W, H), (8, 14, 10, 0)); sh.putalpha(Image.fromarray((shade * 255).astype(np.uint8)))
canvas = Image.alpha_composite(canvas, sh)
# headline
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def fit(text, maxw, size):
    while ImageFont.truetype(FONT, size).getlength(text) > maxw: size -= 2
    return ImageFont.truetype(FONT, size)
lines = [('TIỂU MI', (255, 255, 255)), ('MÁI', (255, 214, 64))]
MAXW = 600
f1 = fit(lines[0][0], MAXW, 190)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
y = 215
for text, col in lines:
    f = f1
    td.text((46, y), text, font=f, fill=col + (255,), stroke_width=9, stroke_fill=(20, 24, 18, 255))
    gd.text((54, y + 10), text, font=f, fill=(0, 0, 0, 190), stroke_width=9, stroke_fill=(0, 0, 0, 190))
    y += int(f.size * 1.02)
glow = glow.filter(ImageFilter.GaussianBlur(8))
out = Image.alpha_composite(Image.alpha_composite(canvas, glow), txt).convert('RGB')
out.save('publishing/thumbnail-tieu-mi-mai.png')
out.resize((320, 180), Image.LANCZOS).save('publishing/thumbnail-tieu-mi-mai_320.png')
print(out.size)
