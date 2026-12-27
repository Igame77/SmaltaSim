"""Station-specific photographic controls. Generic controls remain unchanged."""
import math
import pygame
from config import ASSETS_DIR
from controls.thumbler import Thumbler
from controls.knobs import RotateStepWheel

CONTROL_DIR = ASSETS_DIR / 'PanelControls'


def set_rect(element, rect):
    element.rect = pygame.Rect(rect)
    element.pos_left, element.pos_top = element.rect.topleft
    element.width, element.height = element.rect.size


def registered_toggle(element, pivot, size=(30, 60), horizontal=False, original=False):
    """Keep mounting nut fixed in both states; rotate the entire state canvas."""
    element.startup_rotation = 90 if horizontal else 0
    stem = 'OriginalToggle' if original else 'RegisteredLever'
    size = (size[1], size[0]) if horizontal else size
    element.set_textures(CONTROL_DIR / f'{stem}On.png', CONTROL_DIR / f'{stem}Off.png', size=size)
    element.rect.center = pivot
    element.pos_left, element.pos_top = element.rect.topleft


def crop_disk(background, center, radius):
    result = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    result.blit(background, (radius - center[0], radius - center[1]))
    mask = pygame.Surface(result.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255), (radius, radius), radius - 1)
    result.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return result


def inpaint_disk(background, center, radius):
    """Fill only a circular moving-part footprint from nearby panel material.

    Called at load time on an instance copy; labels and lamps are outside the
    calibrated footprint. The original JPEG is never modified on disk.
    """
    source = center[0] - radius * 2 - 4, center[1]
    if source[0] - radius < 0:
        source = center[0] + radius * 2 + 4, center[1]
    patch = crop_disk(background, source, radius)
    background.blit(patch, (center[0] - radius, center[1] - radius))


def photographic_wheel(element, background, center, radius, angles=None):
    """Extract only a knob, not its scale or lettering, from the original panel."""
    element._img_base = crop_disk(background, center, radius)
    set_rect(element, (center[0] - radius, center[1] - radius, radius * 2, radius * 2))
    element.state_angles = angles
    inpaint_disk(background, center, radius)


def photographic_lamp(element, background, center, radius):
    set_rect(element, (center[0] - radius, center[1] - radius, radius * 2, radius * 2))
    off = crop_disk(background, center, radius)
    on = off.copy()
    glow = pygame.Surface(off.get_size(), pygame.SRCALPHA)
    pygame.draw.circle(glow, (100, 235, 80, 115), (radius, radius), max(2, radius - 4))
    on.blit(glow, (0, 0))
    element._img_off, element._img_on = off, on
