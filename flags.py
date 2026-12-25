"""Seeded geometric civilization flags shared by the viewer and world cards."""
import random


def flag_design(seed, planet_type):
    rng = random.Random(f'pixelplanet-flag-v1:{seed}:{planet_type}')
    palettes = [('#183c46', '#e9cf8d', '#f4eee0'), ('#493e58', '#d8af80', '#f1e5cf'),
                ('#315444', '#d4d9ac', '#f4f0dd'), ('#773d35', '#e0bd7b', '#f3e8d5'),
                ('#344f72', '#e6d4a7', '#f1eee4')]
    base, stripe, emblem = rng.choice(palettes)
    return {'base': base, 'stripe': stripe, 'emblem': emblem,
            'layout': rng.choice(('horizontal', 'vertical', 'cross')),
            'symbol': rng.choice(('circle', 'diamond'))}


def flag_shapes(design, width, height):
    """Return rectangles and one emblem in proportional coordinates."""
    result = [('rectangle', (0, 0, width, height), design['base'])]
    if design['layout'] in ('horizontal', 'cross'):
        result.append(('rectangle', (0, height * .40, width, height * .60), design['stripe']))
    if design['layout'] in ('vertical', 'cross'):
        result.append(('rectangle', (width * .40, 0, width * .60, height), design['stripe']))
    cx, cy, r = width / 2, height / 2, height * .19
    if design['symbol'] == 'circle':
        result.append(('oval', (cx-r, cy-r, cx+r, cy+r), design['emblem']))
    else:
        result.append(('polygon', (cx, cy-r, cx+r, cy, cx, cy+r, cx-r, cy), design['emblem']))
    return result
