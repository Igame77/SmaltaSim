"""Deterministic UI checks, also run inside packaged EXE self-tests.

This is a structural/visual regression check, not an OCR or a claim that the
whole interface is artistically identical to a photograph. LO01-P mounting
geometry is calibrated against NewFramesSmalta/LO01P.png; other panels get
bounds/state/text checks until they have individually calibrated manifests.
"""
from pathlib import Path
import pygame
from config import CANVAS_WIDTH, CANVAS_HEIGHT
from controls.big_button import BigButton
from controls.thumbler import Thumbler
from controls.knobs import PotWheel, RotateStepWheel
from devices.smalta_layout import LO01P_LAYOUT, expected_rect
from ui.plate_renderer import speech_bubble_layout, get_pil_font


def check_interface(device, algorithms=(), screenshot_dir=None):
    errors = []
    checks = 0
    canvas_rect = pygame.Rect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)
    controls = (BigButton, Thumbler, PotWheel, RotateStepWheel)
    names = set()
    for element in device.elements:
        checks += 1
        if element.name in names:
            errors.append(f"Duplicate element: {element.name}")
        names.add(element.name)
        if element.page_key not in device.pages:
            errors.append(f"Unknown page: {element.name}")
        if not isinstance(element, controls):
            continue
        rect = pygame.Rect(element.pos_left, element.pos_top, element.width, element.height)
        if rect != element.rect or not canvas_rect.contains(rect):
            errors.append(f"Invalid hit box: {element.name}")
        if element.name in LO01P_LAYOUT and rect != expected_rect(element.name):
            errors.append(f"Reference geometry mismatch: {element.name}")
        # An isolated render detects invisible released controls even on a busy background.
        before_value = element.value
        before_pressed = getattr(element, '_is_pressed', None)
        try:
            states = []
            for state in (0, 1):
                element.value = state
                if isinstance(element, BigButton):
                    element._is_pressed = bool(state)
                image = pygame.Surface(canvas_rect.size, pygame.SRCALPHA)
                element.draw(image)
                bounds = image.get_bounding_rect(min_alpha=12)
                if not bounds.width or not bounds.height:
                    errors.append(f"Invisible state {state}: {element.name}")
                elif isinstance(element, (Thumbler, BigButton)) and not rect.contains(bounds):
                    errors.append(f"Artwork outside hit box: {element.name}")
                elif not rect.collidepoint(bounds.center):
                    errors.append(f"Misaligned artwork: {element.name}")
                states.append(pygame.image.tobytes(image.subsurface(rect), 'RGBA'))
            if states[0] == states[1]:
                errors.append(f"Indistinguishable states: {element.name}")
        finally:
            element.value = before_value
            if before_pressed is not None:
                element._is_pressed = before_pressed
    for name in LO01P_LAYOUT if device.name == 'LO01_Smalta' else ():
        if name not in names:
            errors.append(f"Missing reference control: {name}")
    # Primary controls must not occlude each other (decorative lights are excluded).
    primary = [e for e in device.elements if e.name in LO01P_LAYOUT]
    for index, first in enumerate(primary):
        for second in primary[index + 1:]:
            if first.page_key == second.page_key and first.rect.colliderect(second.rect):
                errors.append(f"Overlapping controls: {first.name} / {second.name}")
    font = get_pil_font(18, bold=True)
    from ui.hint_renderer import HintRenderer
    hint_renderer = HintRenderer()
    for algorithm in algorithms:
        for action in algorithm.actions:
            checks += 1
            if action.parent_element_name and action.parent_element_name not in names:
                errors.append(f"Unknown action target: {action.parent_element_name}")
            lines, width, height = speech_bubble_layout(action.hint_text)
            if any(font.getlength(line) > width - 24 for line in lines):
                errors.append(f"Clipped hint: {action.parent_element_name}")
            if width > CANVAS_WIDTH - 20 or height > CANVAS_HEIGHT - 20:
                errors.append(f"Oversize hint: {action.parent_element_name}")
            target = device.get_element_by_name(action.parent_element_name)
            if target is not None:
                try:
                    hint_renderer._draw_direct_bubble(
                        pygame.Surface(canvas_rect.size, pygame.SRCALPHA), target, action, 0, 0.5)
                except Exception as exc:
                    errors.append(f"Hint rendering failed: {action.parent_element_name}: {exc}")
    if screenshot_dir:
        path = Path(screenshot_dir)
        path.mkdir(parents=True, exist_ok=True)
        old_page = device.current_page_key
        try:
            for page in device.pages:
                device.current_page_key = page
                image = pygame.Surface(canvas_rect.size)
                device.draw(image)
                pygame.image.save(image, str(path / f'{device.name}_{page.name}.png'))
        finally:
            device.current_page_key = old_page
    return {'device': device.name, 'checks': checks, 'ok': not errors, 'errors': errors}
