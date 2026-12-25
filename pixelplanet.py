"""PixelPlanet: generate a seeded pixel planet and civilization. Python 3.9+."""
import argparse
import math
import random
import struct
import zlib
from pathlib import Path


def png(path, width, height, pixels):
    def chunk(kind, data):
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data) & 0xffffffff)
    raw = b''.join(b'\0' + bytes(pixels[y * width * 3:(y + 1) * width * 3]) for y in range(height))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def noise(rng, width, height, cell):
    cols, rows = (width + cell - 1) // cell + 1, (height + cell - 1) // cell + 1
    grid = [[rng.random() for _ in range(cols)] for _ in range(rows)]
    result = []
    for y in range(height):
        fy = (y % cell) / cell
        fy = fy * fy * (3 - 2 * fy)
        for x in range(width):
            fx = (x % cell) / cell
            fx = fx * fx * (3 - 2 * fx)
            gx, gy = x // cell, y // cell
            a = grid[gy][gx] * (1-fx) + grid[gy][gx+1] * fx
            b = grid[gy+1][gx] * (1-fx) + grid[gy+1][gx+1] * fx
            result.append(a * (1-fy) + b * fy)
    return result


PLANET_TYPES = {
    'earthlike': (((20, 49, 91), (43, 102, 148), (221, 196, 137), (91, 145, 94), (57, 110, 79), (132, 128, 117), (230, 238, 233)), ['coastal cliffs', 'river valleys', 'forest clearings'], ['celebrate the first rain with lanterns', 'exchange handmade charms at harvest']),
    'desert': (((100, 69, 49), (152, 101, 62), (214, 166, 100), (224, 187, 121), (192, 139, 78), (129, 88, 66), (232, 210, 163)), ['oasis settlements', 'sandstone canyons', 'dune villages'], ['navigate the dunes by starlight', 'share water at a midsummer feast']),
    'frozen': (((23, 62, 91), (59, 118, 153), (157, 200, 215), (194, 225, 231), (143, 195, 209), (112, 152, 172), (242, 250, 250)), ['glacial valleys', 'icebound shores', 'snowy mountain villages'], ['carve lanterns from ice', 'gather to celebrate the return of sunlight']),
    'volcanic': (((111, 31, 23), (185, 54, 25), (227, 104, 30), (72, 56, 57), (48, 43, 49), (120, 91, 81), (152, 137, 129)), ['basalt plateaus', 'volcanic foothills', 'ash-covered valleys'], ['forge gifts from volcanic glass', 'tell stories beside geothermal springs']),
}


PLANET_TYPES.update({
    'ocean': (((12, 45, 83), (27, 102, 143), (214, 205, 155), (77, 151, 137), (39, 111, 104), (115, 138, 132), (229, 243, 239)), ['settlements'], ['share stories']),
    'forest': (((27, 68, 75), (49, 108, 100), (176, 171, 119), (89, 139, 76), (41, 96, 59), (105, 115, 86), (214, 228, 204)), ['settlements'], ['share stories']),
    'toxic': (((43, 61, 41), (90, 124, 54), (175, 178, 87), (131, 164, 65), (74, 113, 62), (95, 91, 77), (202, 215, 154)), ['settlements'], ['share stories']),
    'alien': (((47, 30, 75), (110, 69, 126), (219, 150, 161), (175, 101, 139), (110, 75, 116), (129, 110, 142), (232, 201, 220)), ['settlements'], ['share stories']),
    'crystal': (((35, 55, 91), (65, 114, 153), (170, 212, 218), (120, 177, 189), (75, 139, 161), (139, 155, 186), (228, 240, 246)), ['settlements'], ['share stories']),
})


# Each profile keeps the settlement, livelihood and traditions coherent.
CIVILIZATIONS = {
    'earthlike': [
        ('river valleys', 'river navigators and mapmakers', 'float lanterns downstream at harvest'),
        ('forest clearings', 'woodland gardeners and storytellers', 'plant a tree for each new settlement'),
        ('coastal cliffs', 'sailors and cliffside builders', 'celebrate the turning tides with songs'),
        ('fertile wetlands', 'farmers and skilled weavers', 'exchange woven gifts at the first rain'),
        ('island villages', 'boatbuilders and reef explorers', 'gather on the shore to share stories'),
    ],
    'desert': [
        ('oasis settlements', 'waterkeepers and date growers', 'share water at a midsummer feast'),
        ('sandstone canyons', 'stone carvers and canyon guides', 'paint maps on sandstone walls'),
        ('dune villages', 'caravan traders and stargazers', 'navigate the dunes by starlight'),
        ('rocky desert plateaus', 'windcatcher builders and inventors', 'fly bright cloth banners in the evening wind'),
        ('underground desert dwellings', 'potters and seed keepers', 'celebrate rare rainfall with music'),
    ],
    'frozen': [
        ('glacial valleys', 'ice sculptors and storytellers', 'carve lanterns from ice'),
        ('icebound shores', 'fishers and boatbuilders', 'celebrate the return of sunlight'),
        ('snowy mountain villages', 'wool weavers and mountain guides', 'hang woven flags for returning travelers'),
        ('geothermal springs', 'greenhouse growers and inventors', 'share a feast at the warm springs'),
        ('frozen plains', 'sled makers and sky watchers', 'trace constellations in the snow'),
    ],
    'volcanic': [
        ('basalt plateaus', 'stone masons and bridge builders', 'forge gifts from volcanic glass'),
        ('volcanic foothills', 'mineral collectors and artisans', 'tell stories beside geothermal springs'),
        ('ash-covered valleys', 'farmers and soil keepers', 'plant gardens after the ash settles'),
        ('lava-carved caverns', 'glassworkers and lantern makers', 'light glowing lanterns at the new moon'),
        ('geothermal highlands', 'engineers and hot spring caretakers', 'gather at the springs to welcome travelers'),
    ],
}


CIVILIZATIONS.update({
    'ocean': [('island villages', 'sailors and reef explorers', 'float lanterns across the lagoon'), ('coastal cliffs', 'navigators and boatbuilders', 'share stories of the tides'), ('coral shores', 'fishers and weavers', 'celebrate the changing currents')],
    'forest': [('forest clearings', 'gardeners and woodworkers', 'plant trees for new generations'), ('woodland villages', 'herbalists and storytellers', 'gather beneath the oldest trees'), ('mossy highlands', 'weavers and trail keepers', 'exchange gifts at the first rain')],
    'toxic': [('sheltered plateaus', 'alchemists and careful gardeners', 'gather under covered walkways'), ('protected valleys', 'filter makers and researchers', 'celebrate the clearing winds'), ('sealed settlements', 'inventors and resource keepers', 'share preserved seeds each year')],
    'alien': [('strange highlands', 'stargazers and explorers', 'map the changing night sky'), ('unusual valleys', 'artists and collectors', 'display curious stones at festivals'), ('distant plateaus', 'inventors and storytellers', 'sing beneath the stars')],
    'crystal': [('crystal valleys', 'stonecutters and artisans', 'exchange polished crystals'), ('shimmering hills', 'sculptors and mapmakers', 'celebrate the first light of spring'), ('mineral caverns', 'lantern makers and explorers', 'mark paths with reflective stones')],
})


def generate_civilization(seed, planet_type):
    """Pick a type-specific culture independently from map dimensions."""
    rng = random.Random(f'pixelplanet-civilization-v2:{seed}:{planet_type}')
    beginnings = ('ar', 'bel', 'cor', 'dra', 'el', 'fa', 'gar', 'ha', 'is', 'ka', 'lor', 'mer', 'na', 'or', 'sel', 'tha', 'va', 'zen')
    middles = ('a', 'e', 'i', 'o', 'u', 'ai', 'en', 'or')
    endings = ('dan', 'ri', 'kai', 'mir', 'lan', 'shi', 'wen', 'th', 'var', 'nis', 'tun', 'rae')
    people = (rng.choice(beginnings) + rng.choice(middles) + rng.choice(endings)).capitalize()
    home, culture, tradition = rng.choice(CIVILIZATIONS[planet_type])
    return people, home, culture, tradition


def generate_history(seed, planet_type, people):
    """Create a reproducible fictional timeline without changing terrain generation."""
    rng = random.Random(f'pixelplanet-history-v1:{seed}:{planet_type}')
    discoveries = {
        'earthlike': ['charted the rivers', 'discovered fertile valleys'],
        'desert': ['found a hidden oasis', 'charted safe routes across the dunes'],
        'frozen': ['mapped a passage through the ice', 'found a sheltered glacial valley'],
        'volcanic': ['discovered volcanic glass', 'mapped safe paths across the basalt'],
        'legacy': ['charted their homeland', 'mapped the night sky'],
        'ocean': ['charted island routes', 'mapped the ocean currents'],
        'forest': ['mapped woodland trails', 'discovered a sheltered grove'],
        'toxic': ['found a sheltered valley', 'developed a way to filter water'],
        'alien': ['charted the strange terrain', 'mapped the unfamiliar stars'],
        'crystal': ['discovered a crystal valley', 'mapped a network of mineral caverns'],
    }
    events = [
        f'The {people} established their first permanent settlement.',
        f'They {rng.choice(discoveries[planet_type])}.',
        rng.choice(['A great storm reshaped their home.', 'A long season of hardship brought communities together.', 'A natural disaster damaged their oldest settlement.']),
        rng.choice(['Travelers connected distant communities.', 'Builders raised a meeting place for neighboring settlements.', 'A generation of storytellers preserved their shared history.']),
    ]
    years = sorted(rng.sample(range(10, 1000), len(events)))
    return '\n'.join(f'Year {year}: {event}' for year, event in zip(years, events))


def generate_city_details(seed, planet_type, size, x, y):
    """Generate city flavor independently of map and location placement."""
    rng = random.Random(f'pixelplanet-city-v1:{seed}:{planet_type}:{size}:{x}:{y}')
    specialties = {
        'earthlike': ['river trade', 'orchard farming', 'boatbuilding', 'woven textiles'],
        'desert': ['water conservation', 'caravan trade', 'sandstone carving', 'pottery'],
        'frozen': ['ice carving', 'sled making', 'greenhouse farming', 'wool weaving'],
        'volcanic': ['glassworking', 'stone masonry', 'geothermal craft', 'mineral trading'],
        'legacy': ['cartography', 'farming', 'craftwork', 'trade'],
        'ocean': ['navigation', 'boatbuilding', 'fishing'],
        'forest': ['woodcraft', 'gardening', 'textiles'],
        'toxic': ['filtration', 'research', 'seed preservation'],
        'alien': ['stargazing', 'exploration', 'art'],
        'crystal': ['gem cutting', 'sculpture', 'lantern making'],
    }
    return {
        'population': rng.randint(2, 90) * 100,
        'specialty': rng.choice(specialties[planet_type]),
        'architecture': rng.choice(['closely clustered homes', 'terraced buildings', 'a central market square', 'winding streets and courtyards']),
        'local custom': rng.choice(['share stories at dusk', 'celebrate a yearly lantern festival', 'welcome visitors with handmade gifts', 'gather for music on market days']),
    }


LANDMARK_STORIES = {
    'Ancient Grove': ('Travelers found old ribbons tied to the oldest branches. Each carried a wish for a safe journey.', 'Beneath the roots, a carved marker records the names of families who once met here each spring.'),
    'Standing Stones': ('The stones line up with the sunrise on one day each year. No one remembers who first placed them.', 'A worn path links the stones to an old meeting ground where neighboring communities once traded.'),
    'Sunstone Arch': ('At dawn, the arch casts a narrow band of light across an old caravan trail.', 'Travelers once used the arch as a landmark to find shelter during long desert crossings.'),
    'Ancient Well': ('A faded carving inside the well marks the water levels of seasons long past.', 'An old cup hangs beside the well, a reminder of travelers who shared water here.'),
    'Ice Pillars': ('Fine layers in the ice preserve traces of countless winters. Local guides read them like pages.', 'A small cairn nearby marks the route followed by the first travelers through the ice.'),
    'Old Observatory': ('A weathered chart inside the observatory records a sky that looks almost familiar.', 'The remains of a viewing instrument still point toward a bright seasonal star.'),
    'Obsidian Ridge': ('Fragments of polished glass along the ridge show where craftspeople once gathered material.', 'A narrow trail crosses the ridge, worn smooth by generations of careful travelers.'),
    'Coral Spire': ('Sailors use the spire to navigate shallow waters.', 'A weathered marker records a safe passage through the reefs.'),
    'Whispering Grove': ('Wind moves through the grove in a pattern locals recognize.', 'A trail of carved stones winds through the trees.'),
    'Silent Vent': ('Early explorers marked the vent on their oldest maps.', 'A sheltered observation post stands nearby.'),
    'Wandering Stones': ('The stones cast unusual shadows at dawn.', 'A path connects the stones to a long-abandoned camp.'),
    'Crystal Arch': ('The arch catches the first light of day.', 'Carved markings show where travelers once met beneath the arch.'),
    'Old Forge': ('A half-finished glass ornament rests in the ashes of the old forge.', 'Marks on the anvil suggest the forge was once a meeting place for craftspeople from distant settlements.'),
}


def generate_discovery(seed, planet_type, size, x, y, name):
    """Choose a reproducible story tied to the discovered landmark."""
    rng = random.Random(f'pixelplanet-discovery-v1:{seed}:{planet_type}:{size}:{x}:{y}:{name}')
    return rng.choice(LANDMARK_STORIES[name])


def generate_locations(seed, planet_type, size, land_tiles):
    """Place named locations on non-polar land with deterministic spacing."""
    rng = random.Random(f'pixelplanet-locations-v1:{seed}:{planet_type}:{size}')
    candidates = list(land_tiles)
    rng.shuffle(candidates)
    names = ['Alder', 'Briar', 'Cinder', 'Dawn', 'Elder', 'Frost', 'Grove', 'Haven', 'Ivory', 'Juniper', 'Kestrel', 'Lumen', 'Morrow', 'North', 'Opal', 'River', 'Stone', 'Vale']
    rng.shuffle(names)
    landmarks = {
        'earthlike': [('Ancient Grove', 'An old grove where travelers leave small offerings.'), ('Standing Stones', 'Weathered stones mark a gathering place.')],
        'desert': [('Sunstone Arch', 'A natural arch rises above the desert.'), ('Ancient Well', 'A historic well offers shelter to travelers.')],
        'frozen': [('Ice Pillars', 'Tall formations of ice catch the pale light.'), ('Old Observatory', 'An abandoned lookout once tracked the winter sky.')],
        'volcanic': [('Obsidian Ridge', 'A dark ridge of volcanic glass crosses the landscape.'), ('Old Forge', 'A ruined forge stands among ancient basalt.')],
        'ocean': [('Coral Spire', 'A tall formation marks a coastal route.'), ('Ancient Well', 'An old well offers shelter to travelers.')],
        'forest': [('Whispering Grove', 'A grove sits beside an old woodland trail.'), ('Standing Stones', 'Weathered stones mark a gathering place.')],
        'toxic': [('Silent Vent', 'A vent rises above the sheltered terrain.'), ('Old Observatory', 'An abandoned lookout overlooks the landscape.')],
        'alien': [('Wandering Stones', 'Unusual stones dot the landscape.'), ('Standing Stones', 'Weathered stones mark a gathering place.')],
        'crystal': [('Crystal Arch', 'A glittering arch rises from the landscape.'), ('Obsidian Ridge', 'A ridge of dark mineral crosses the landscape.')],
        'legacy': [('Standing Stones', 'Weathered stones mark a gathering place.'), ('Old Observatory', 'An abandoned lookout once tracked the sky.')],
    }
    landmark_pool = list(landmarks[planet_type])
    rng.shuffle(landmark_pool)
    chosen = []
    min_distance = max(4, size // 8)
    for x, y in candidates:
        if any((x-item['x'])**2 + (y-item['y'])**2 < min_distance**2 for item in chosen):
            continue
        index = len(chosen)
        if index < 3:
            name = names[index] + rng.choice(['hold', 'haven', 'port', 'stead'])
            kind, description = 'City', 'A settlement where people gather, trade, and share stories.'
        else:
            name, description = landmark_pool[index - 3]
            kind = 'Landmark'
        location = {'x': x, 'y': y, 'kind': kind, 'name': name, 'description': description}
        if kind == 'City':
            location.update(generate_city_details(seed, planet_type, size, x, y))
        else:
            location['discovery'] = generate_discovery(seed, planet_type, size, x, y, name)
        chosen.append(location)
        if len(chosen) == 5:
            break
    return chosen


def generate(seed, size, scale, output, planet_type='legacy', locations=None):
    if planet_type != 'legacy' and planet_type not in PLANET_TYPES:
        raise ValueError(f'Unknown planet type: {planet_type}')
    rng = random.Random(seed)
    palettes = [((20, 49, 91), (43, 102, 148), (221, 196, 137), (91, 145, 94), (57, 110, 79), (132, 128, 117), (230, 238, 233)),
                ((36, 31, 79), (91, 75, 146), (218, 159, 146), (169, 105, 128), (119, 74, 115), (146, 125, 150), (239, 218, 228)),
                ((17, 69, 77), (40, 131, 133), (224, 185, 117), (173, 155, 87), (104, 126, 72), (146, 123, 100), (233, 228, 202))]
    palette = rng.choice(palettes)
    if planet_type != 'legacy':
        palette = PLANET_TYPES[planet_type][0]
    layers = [(noise(rng, size, size, cell), weight) for cell, weight in [(32, .55), (16, .28), (8, .12), (4, .05)]]
    pixels = []
    land_tiles = []
    for y in range(size):
        for x in range(size):
            v = sum(layer[y * size + x] * weight for layer, weight in layers)
            if planet_type == 'ocean':
                v -= .07
            polar = abs(2 * y / (size - 1) - 1)
            if v >= .49 and polar <= .84:
                land_tiles.append((x, y))
            if v < .35: color = palette[0]
            elif v < .46: color = palette[1]
            elif polar > .84: color = palette[6]
            elif v < .49: color = palette[2]
            elif v < .60: color = palette[3]
            elif v < .68: color = palette[4]
            else: color = palette[5]
            pixels.extend(color)
    enlarged = []
    for y in range(size):
        row = []
        for x in range(size):
            row.extend(pixels[(y*size+x)*3:(y*size+x+1)*3] * scale)
        for _ in range(scale):
            enlarged.extend(row)
    png(output, size * scale, size * scale, enlarged)
    if locations is not None:
        locations[:] = generate_locations(seed, planet_type, size, land_tiles)
    def name():
        return (rng.choice(['ve','or','za','ka','lu','no','ae','thi']) + rng.choice(['ra','lyn','var','ria','nia','ron','tis'])).capitalize()
    planet, people = name(), name()
    terrain = rng.choice(['coastal cliffs', 'river valleys', 'mountain plateaus', 'island settlements', 'forest clearings'])
    if planet_type != 'legacy':
        terrain = rng.choice(PLANET_TYPES[planet_type][1])
    culture = rng.choice(['stargazers and storytellers', 'curious inventors', 'skilled navigators', 'farmers and festival makers', 'artists and cartographers'])
    tradition = rng.choice(['celebrate the first rain with lanterns', 'name their ships after constellations', 'paint maps on woven cloth', 'tell stories beneath the night sky', 'exchange handmade charms at harvest'])
    if planet_type != 'legacy':
        tradition = rng.choice(PLANET_TYPES[planet_type][2])
    if planet_type != 'legacy':
        people, terrain, culture, tradition = generate_civilization(seed, planet_type)
    type_line = f'Type: {planet_type.capitalize()}\n' if planet_type != 'legacy' else ''
    history = generate_history(seed, planet_type, people)
    return f'Planet: {planet}\n{type_line}Seed: {seed}\nCivilization: The {people}\nHome: {terrain.capitalize()}\nKnown for: {culture.capitalize()}\nTradition: They {tradition}.\nMap: {output}\n\nHistory:\n{history}\n'


def main():
    parser = argparse.ArgumentParser(description='Generate a pixel-art planet map and a tiny civilization.')
    parser.add_argument('--seed', type=int, help='Integer seed; reuse it to recreate a planet.')
    parser.add_argument('--size', type=int, default=128, help='Map width and height in pixels before scaling (32-512; default: 128).')
    parser.add_argument('--scale', type=int, default=4, help='Pixel enlargement factor (1-8; default: 4).')
    parser.add_argument('--output', default='planet.png', help='Output PNG path (default: planet.png).')
    parser.add_argument('--type', choices=['legacy', *PLANET_TYPES], default='legacy', help='Planet type (default: legacy).')
    args = parser.parse_args()
    if not 32 <= args.size <= 512 or not 1 <= args.scale <= 8:
        parser.error('size must be 32-512 and scale must be 1-8')
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1_000_000_000)
    try:
        print(generate(seed, args.size, args.scale, args.output, args.type))
    except OSError as exc:
        parser.exit(1, f'Could not write image: {exc}\n')


if __name__ == '__main__':
    main()
