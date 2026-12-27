"""Regression coverage for isolated station skins and background transparency."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from PIL import Image

from config import Assets
from controls.thumbler import Thumbler
from controls.big_button import BigButton
from controls.knobs import RotateStepWheel
from controls.textures import load_texture
from devices.device_base import DeviceBase
from devices.smalta import create_smalta_device, SmaltaPage
from devices.rls_onc import create_rls_device


@pytest.fixture(autouse=True)
def display():
    pygame.init()
    pygame.display.set_mode((1280, 720))
    yield


def test_station_skins_do_not_mutate_shared_controls():
    rls_before = create_rls_device()
    defaults = (Thumbler._img_on, Thumbler._img_off,
                BigButton._img_on, BigButton._img_off, RotateStepWheel._img_base)
    smalta = create_smalta_device()
    rls_after = create_rls_device()
    assert defaults == (Thumbler._img_on, Thumbler._img_off,
                        BigButton._img_on, BigButton._img_off, RotateStepWheel._img_base)
    for first, second in zip(rls_before.elements, rls_after.elements):
        if isinstance(first, Thumbler):
            assert first._img_on is second._img_on
            assert first._img_off is second._img_off
            assert first.rect == second.rect
            assert first.rendered_on.get_size() == first.rect.size
    for element in smalta.elements:
        if isinstance(element, Thumbler):
            assert element._img_on is not Thumbler._img_on
            assert element._img_off is not Thumbler._img_off
            assert element.rendered_on.get_size() == (element.width, element.height)
        elif isinstance(element, BigButton):
            assert element._img_off is not BigButton._img_off
        elif isinstance(element, RotateStepWheel):
            assert element._img_base is not RotateStepWheel._img_base


@pytest.mark.parametrize("asset", [
    Assets.SMALTA_TOGGLE_ON, Assets.SMALTA_TOGGLE_OFF,
    Assets.SMALTA_LEVER_ON, Assets.SMALTA_LEVER_OFF,
    Assets.SMALTA_BUTTON_ON, Assets.SMALTA_BUTTON_OFF, Assets.SMALTA_STEP_WHEEL,
    Assets.SMALTA_CREAM_TOGGLE, Assets.SMALTA_BRIGHTNESS,
    Assets.SMALTA_PANEL_LEVER_ON, Assets.SMALTA_PANEL_LEVER_OFF,
])
def test_skins_are_transparent_and_cached(asset):
    with Image.open(asset) as image:
        assert image.mode == "RGBA"
        assert image.getextrema()[3][0] == 0
    surface = load_texture(asset, (40, 40))
    assert surface.get_flags() & pygame.SRCALPHA
    assert surface is load_texture(asset, (40, 40))


def test_background_composites_transparency_with_initialized_display(tmp_path):
    from config import CANVAS_WIDTH, CANVAS_HEIGHT
    image = Image.new("RGBA", (CANVAS_WIDTH, CANVAS_HEIGHT), (200, 30, 40, 0))
    center = (CANVAS_WIDTH // 2, CANVAS_HEIGHT // 2)
    image.putpixel(center, (10, 20, 30, 255))
    path = tmp_path / "transparent.png"
    image.save(path)
    device = DeviceBase("test", "test", [0], 0)
    device.set_background(0, path)
    assert device.page_backgrounds[0].get_at((0, 0))[:3] == (20, 24, 28)
    assert device.page_backgrounds[0].get_at(center) == (10, 20, 30, 255)


def test_skin_preserves_hit_box_and_switch_behavior():
    device = create_smalta_device()
    switch = device.get_element_by_name("lo01p_thumbler_power")
    device.current_page_key = SmaltaPage.LO01P
    switch.is_enabled = True
    initial, rect = switch.value, switch.rect.copy()
    switch.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    assert switch.value != initial
    assert switch.rect == rect
    device.draw(pygame.Surface((1280, 720)))
    switch.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    assert switch.value == initial
