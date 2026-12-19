import json
import os

from easy_thumbnails.files import get_thumbnailer


def get_svelte_manifest(path):
    if not os.path.exists(path):
        print(f'Path {path} not found')
        return {}

    try:
        with open(os.path.join(path, 'manifest.json'), 'r', encoding='utf-8') as file:
            return json.load(file)

    except json.JSONDecodeError:
        print('Reading JSON file error')
        return {}


def get_thumb(image_field, size=(800, 0), crop=False):
    if not image_field:
        return None

    url_lower = image_field.url.lower()
    if url_lower.endswith('.svg') or '.svg?' in url_lower:
        return image_field.url

    try:
        options = {'size': size, 'crop': crop, 'quality': 80}
        return get_thumbnailer(image_field).get_thumbnail(options).url

    except Exception:
        return image_field.url
