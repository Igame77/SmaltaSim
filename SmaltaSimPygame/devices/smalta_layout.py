"""LO01-P geometry measured on the assembled 1275 x 850 reference preview.

Coordinates are independent of the legacy C# artwork. The source PNG is
1536 x 1024; both have the same aspect ratio and use uniform canvas scaling.
"""
import pygame
from config import CANVAS_WIDTH, CANVAS_HEIGHT

REFERENCE_SIZE = (1275, 850)
# Geometry mirrors the assembled example; only the illuminated state
# differs naturally from the reference photograph.
# name: (centre x, centre y, width, height) in the assembled reference.
LO01P_LAYOUT = {
    **{f"lo01p_thumbler_{i}channel": (313, y, 52, 26)
       for i, y in enumerate((352, 396, 440, 484), 1)},
    "lo01p_thumbler_simulator": (291, 643, 60, 65),
    "lo01p_thumbler_antenna_leftside": (555, 643, 60, 65),
    "lo01p_thumbler_antenna_rightside": (645, 643, 60, 65),
    "lo01p_thumbler_light": (645, 719, 52, 52),
    "lo01p_button_reciever_glow_on": (381, 643, 61, 61),
    "lo01p_button_reciever_glow_off": (381, 719, 61, 61),
    "lo01p_button_transmitter_on": (467, 643, 61, 61),
    "lo01p_button_transmitter_off": (467, 719, 61, 61),
    "lo01p_button_control": (291, 719, 61, 61),
    "lo01p_button_eject": (555, 719, 61, 61),
    "lo01p_brightness": (727, 719, 66, 66),
    **{name: (x, 148, 28, 86) for name, x in zip((
        "lo01p_thumbler_power", "lo01p_thumbler_cold",
        "lo01p_thumbler_autosarpp", "lo01p_thumbler_aircontrol"),
        (1018, 1061, 1104, 1147))},
    **{name: (x, 691, 28, 86) for name, x in zip((
        "lo01p_thumbler_cooler", "lo01p_thumbler_light_maintance",
        "lo01p_thumbler_light_advanced", "lo01p_thumbler_light_table"),
        (1018, 1061, 1104, 1147))},
}


def expected_rect(name):
    cx, cy, w, h = LO01P_LAYOUT[name]
    scale = min(CANVAS_WIDTH / REFERENCE_SIZE[0], CANVAS_HEIGHT / REFERENCE_SIZE[1])
    ox = (CANVAS_WIDTH - round(REFERENCE_SIZE[0] * scale)) // 2
    oy = (CANVAS_HEIGHT - round(REFERENCE_SIZE[1] * scale)) // 2
    rect = pygame.Rect(0, 0, round(w * scale), round(h * scale))
    rect.center = (ox + round(cx * scale), oy + round(cy * scale))
    return rect


def apply_layout(element):
    if element.name not in LO01P_LAYOUT:
        return
    rect = expected_rect(element.name)
    element.pos_left, element.pos_top = rect.topleft
    element.width, element.height = rect.size
    element.rect = rect
    # Round replacement toggles must not inherit a 90-degree legacy rotation.
    from controls.thumbler import Thumbler
    if isinstance(element, Thumbler):
        element.startup_rotation = 0
    # Station controls are rotated once by registered_toggle after layout.

