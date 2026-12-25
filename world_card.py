"""Export a shareable world card. Requires Pillow."""
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont
from flags import flag_design, flag_shapes


def _font(size, bold=False):
    names = ['arialbd.ttf', 'DejaVuSans-Bold.ttf'] if bold else ['arial.ttf', 'DejaVuSans.ttf']
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def export_card(map_path, description, destination, seed=None, planet_type=None, locations=None):
    """Save a PNG card for the displayed map and its generated details."""
    fields = {}
    summary = description.partition('\nHistory:\n')[0]
    for line in summary.splitlines():
        key, sep, value = line.partition(': ')
        if sep:
            fields[key] = value
    if locations is not None:
        from marker_export import map_with_markers
        planet_map = map_with_markers(map_path, locations).resize((512, 512), Image.Resampling.NEAREST)
    else:
        with Image.open(map_path) as source:
            planet_map = source.convert('RGB').resize((512, 512), Image.Resampling.NEAREST)
    card = Image.new('RGB', (1200, 760), '#10141e')
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((24, 24, 1176, 736), radius=26, fill='#1a2130')
    draw.text((52, 48), 'PIXELPLANET', font=_font(20, True), fill='#a6edc4')
    name = fields.get('Planet', 'Unknown world')
    draw.text((52, 86), name, font=_font(44, True), fill='#eff3f6')
    draw.text((52, 146), 'A procedurally generated world', font=_font(19), fill='#aebbd0')
    if seed is not None and planet_type is not None:
        for shape, coords, color in flag_shapes(flag_design(seed, planet_type), 120, 80):
            translated = tuple(value + (1020 if index % 2 == 0 else 60) for index, value in enumerate(coords))
            if shape == 'oval':
                draw.ellipse(translated, fill=color)
            elif shape == 'polygon':
                draw.polygon(translated, fill=color)
            else:
                draw.rectangle(translated, fill=color)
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
