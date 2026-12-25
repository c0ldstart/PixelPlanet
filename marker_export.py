"""Optional marker overlays for PNG exports (requires Pillow)."""
from PIL import Image, ImageDraw


def map_with_markers(map_path, locations):
    with Image.open(map_path) as source:
        image = source.convert('RGB')
    draw = ImageDraw.Draw(image)
    # The desktop viewer produces 128 x 128 tile maps, scaled to 512 x 512.
    sx, sy = image.width / 128, image.height / 128
    radius = max(2, round(min(sx, sy) * 1.25))
    for loc in locations:
        x, y = (loc['x'] + .5) * sx, (loc['y'] + .5) * sy
        color = '#f9e3aa' if loc['kind'] == 'City' else '#a8e6df'
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color, outline='#181818', width=max(1, radius // 3))
    return image
