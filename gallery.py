"""Local snapshots of PixelPlanet worlds."""
import base64
import json
import os
import tempfile
import uuid
from pathlib import Path

GALLERY_DIR = Path.home() / '.pixelplanet' / 'gallery'


def save_world(seed, planet_type, description, locations, png_bytes, directory=GALLERY_DIR):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    record = {'version': 1, 'seed': seed, 'type': planet_type, 'description': description,
              'locations': locations, 'png': base64.b64encode(png_bytes).decode('ascii')}
    target = directory / (uuid.uuid4().hex + '.json')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=directory, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(record, handle, ensure_ascii=False)
        os.replace(temporary, target)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
    return target


def load_world(path):
    with Path(path).open(encoding='utf-8') as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or data.get('version') != 1:
        raise ValueError('Unsupported gallery file')
    if not isinstance(data.get('seed'), int) or not isinstance(data.get('type'), str):
        raise ValueError('Invalid world identity')
    if not isinstance(data.get('description'), str) or not isinstance(data.get('locations'), list):
        raise ValueError('Invalid world details')
    try:
        data['png'] = base64.b64decode(data['png'], validate=True)
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError('Invalid map data') from exc
    if not data['png'].startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Invalid PNG map')
    return data


def list_worlds(directory=GALLERY_DIR):
    directory = Path(directory)
    if not directory.exists():
        return []
    worlds = []
    for path in sorted(directory.glob('*.json')):
        try:
            data = load_world(path)
            name = next((line.partition(': ')[2] for line in data['description'].splitlines() if line.startswith('Planet: ')), 'Unknown')
            worlds.append((path, name, data['type'], data['seed']))
        except (OSError, ValueError, json.JSONDecodeError, UnicodeError):
            continue
    return worlds
