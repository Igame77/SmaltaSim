"""Reproducible, local-only extraction of controls from supplied simulators.

No downloaded artwork. Original assets stay untouched. Pillow is also a runtime
project dependency; numpy/cv2 are deliberately not needed by this build step.
"""
from pathlib import Path
import hashlib
import json
import math
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'SmaltaSimPygame' / 'assets'
OUT = ASSETS / 'PanelControls'
SOURCES = ROOT / 'ВСП03/Сорбция/Симулятор Сорбция/Сорбция/Images/Kpa/Elements'


def registered(image, pivot, size=(60, 120), target=(30, 60)):
    result = Image.new('RGBA', size)
    result.alpha_composite(image, (target[0] - pivot[0], target[1] - pivot[1]))
    return result


def extract():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for state in ('off', 'on'):
        source = SOURCES / f'trigger2_{state}.png'
        image = Image.open(source).convert('RGBA')
        image.save(OUT / f'OriginalToggle{state.title()}.png')
        manifest.append({'source': str(source.relative_to(ROOT)), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()})
    # The separate supplied lever photographs have their mounting nuts at
    # DIFFERENT coordinates. Align the nuts, never the image bounding boxes.
    # Shared 60x120 canvas puts the two photographed nuts at exactly (30, 60).
    for state, name, pivot in [('On', 'Рычаг2.6.png', (18, 53)), ('Off', 'Рычаг2.7.png', (15, 15))]:
        source = ROOT / 'NewFramesSmalta' / name
        image = Image.open(source).convert('RGBA')
        registered(image, pivot).save(OUT / f'RegisteredLever{state}.png')
        manifest.append({'source': str(source.relative_to(ROOT)), 'pivot': pivot,
                         'registered_pivot': [30, 60], 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()})
    (OUT / 'sources.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    extract()
