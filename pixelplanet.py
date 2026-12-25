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


def generate(seed, size, scale, output):
    rng = random.Random(seed)
    palettes = [((20, 49, 91), (43, 102, 148), (221, 196, 137), (91, 145, 94), (57, 110, 79), (132, 128, 117), (230, 238, 233)),
                ((36, 31, 79), (91, 75, 146), (218, 159, 146), (169, 105, 128), (119, 74, 115), (146, 125, 150), (239, 218, 228)),
                ((17, 69, 77), (40, 131, 133), (224, 185, 117), (173, 155, 87), (104, 126, 72), (146, 123, 100), (233, 228, 202))]
    palette = rng.choice(palettes)
    layers = [(noise(rng, size, size, cell), weight) for cell, weight in [(32, .55), (16, .28), (8, .12), (4, .05)]]
    pixels = []
    for y in range(size):
        for x in range(size):
            v = sum(layer[y * size + x] * weight for layer, weight in layers)
            polar = abs(2 * y / (size - 1) - 1)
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
    def name():
        return (rng.choice(['ve','or','za','ka','lu','no','ae','thi']) + rng.choice(['ra','lyn','var','ria','nia','ron','tis'])).capitalize()
    planet, people = name(), name()
    terrain = rng.choice(['coastal cliffs', 'river valleys', 'mountain plateaus', 'island settlements', 'forest clearings'])
    culture = rng.choice(['stargazers and storytellers', 'curious inventors', 'skilled navigators', 'farmers and festival makers', 'artists and cartographers'])
    tradition = rng.choice(['celebrate the first rain with lanterns', 'name their ships after constellations', 'paint maps on woven cloth', 'tell stories beneath the night sky', 'exchange handmade charms at harvest'])
    return f'Planet: {planet}\nSeed: {seed}\nCivilization: The {people}\nHome: {terrain.capitalize()}\nKnown for: {culture.capitalize()}\nTradition: They {tradition}.\nMap: {output}\n'


def main():
    parser = argparse.ArgumentParser(description='Generate a pixel-art planet map and a tiny civilization.')
    parser.add_argument('--seed', type=int, help='Integer seed; reuse it to recreate a planet.')
    parser.add_argument('--size', type=int, default=128, help='Map width and height in pixels before scaling (32-512; default: 128).')
    parser.add_argument('--scale', type=int, default=4, help='Pixel enlargement factor (1-8; default: 4).')
    parser.add_argument('--output', default='planet.png', help='Output PNG path (default: planet.png).')
    args = parser.parse_args()
    if not 32 <= args.size <= 512 or not 1 <= args.scale <= 8:
        parser.error('size must be 32-512 and scale must be 1-8')
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1_000_000_000)
    try:
        print(generate(seed, args.size, args.scale, args.output))
    except OSError as exc:
        parser.exit(1, f'Could not write image: {exc}\n')


if __name__ == '__main__':
    main()
