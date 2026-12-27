"""Capture reproducible device states without network/external simulator processes."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import sys
from pathlib import Path
import pygame
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from devices.smalta import create_smalta_device
from devices.rls_onc import create_rls_device
from controls.thumbler import Thumbler
from controls.big_button import BigButton
from controls.knobs import RotateStepWheel, PotWheel


def capture(output):
    pygame.init()
    pygame.display.set_mode((1600, 800))
    output.mkdir(parents=True, exist_ok=True)
    for factory in (create_smalta_device, create_rls_device):
        device = factory()
        for page in device.pages:
            device.current_page_key = page
            elements = device.get_elements_for_page(page)
            prefix = f'{device.name}_{page.name}'
            for state in ('default', 'on', 'off'):
                if state != 'default':
                    for e in elements:
                        if isinstance(e, (Thumbler, BigButton)):
                            e.value = int(state == 'on')
                            if isinstance(e, BigButton):
                                e._is_pressed = bool(e.value)
                        elif isinstance(e, (RotateStepWheel, PotWheel)):
                            e.value = e.max_value - (1 if isinstance(e, RotateStepWheel) else 0) if state == 'on' else getattr(e, 'min_value', 0)
                        elif 'lamp' in e.name or 'arrow' in e.name or 'noise' in e.name or hasattr(e, 'panel_artwork'):
                            e.value = (100 if 'noise' in e.name else 7 if 'arrow' in e.name else 1) if state == 'on' else 0
                            if hasattr(e, 'current_rotation'):
                                e.current_rotation = e.startup_rotation + e.coefficient * e.value
                image = pygame.Surface((1600, 800))
                device.draw(image)
                pygame.image.save(image, str(output / f'{prefix}_{state}.png'))
            image = Image.frombytes('RGB', (1600, 800), pygame.image.tobytes(device.page_backgrounds[page], 'RGB'))
            draw = ImageDraw.Draw(image)
            for x in range(0, 1600, 100):
                draw.line((x, 0, x, 800), fill=(80, 100, 80))
                draw.text((x + 2, 4), str(x), fill='yellow')
            for y in range(0, 800, 100):
                draw.line((0, y, 1600, y), fill=(80, 100, 80))
                draw.text((2, y + 5), str(y), fill='yellow')
            for i, e in enumerate(elements):
                if isinstance(e, (Thumbler, BigButton, PotWheel, RotateStepWheel)):
                    r = e.rect
                    draw.rectangle((r.left, r.top, r.right, r.bottom), outline='red', width=2)
                    draw.text((r.left, r.top - 12), f'{i}', fill='red')
            image.resize((1200, 600)).save(output / f'{prefix}_geometry.jpg')
            print(prefix, [(i, e.name, tuple(e.rect)) for i, e in enumerate(elements)])
    pygame.quit()


if __name__ == '__main__':
    capture(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'visual-audit' / 'states')
