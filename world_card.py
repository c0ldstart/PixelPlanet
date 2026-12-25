"""Export a shareable world card. Requires Pillow."""
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont


def _font(size, bold=False):
    names = ['arialbd.ttf', 'DejaVuSans-Bold.ttf'] if bold else ['arial.ttf', 'DejaVuSans.ttf']
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def export_card(map_path, description, destination):
    """Save a PNG card for the displayed map and its generated details."""
    fields = {}
    summary = description.partition('\nHistory:\n')[0]
    for line in summary.splitlines():
        key, sep, value = line.partition(': ')
        if sep:
            fields[key] = value
    with Image.open(map_path) as source:
        planet_map = source.convert('RGB').resize((512, 512), Image.Resampling.NEAREST)
    card = Image.new('RGB', (1200, 760), '#10141e')
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((24, 24, 1176, 736), radius=26, fill='#1a2130')
    draw.text((52, 48), 'PIXELPLANET', font=_font(20, True), fill='#a6edc4')
    name = fields.get('Planet', 'Unknown world')
    draw.text((52, 86), name, font=_font(44, True), fill='#eff3f6')
    draw.text((52, 146), 'A procedurally generated world', font=_font(19), fill='#aebbd0')
    card.paste(planet_map, (52, 190))
    x, y = 610, 190
    for key in ('Type', 'Seed', 'Civilization', 'Home', 'Known for', 'Tradition'):
        if key not in fields:
            continue
        draw.text((x, y), key.upper(), font=_font(16, True), fill='#aebbd0')
        y += 23
        for line in textwrap.wrap(fields[key], width=38, break_long_words=True):
            draw.text((x, y), line, font=_font(20), fill='#eff3f6')
            y += 26
        y += 16
    draw.text((610, 675), 'Generate your own world with PixelPlanet', font=_font(16), fill='#a6edc4')
    card.save(Path(destination), format='PNG')
