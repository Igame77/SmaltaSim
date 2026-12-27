"""Regression tests for pivot-registered photographic controls."""
import os
import sys
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
import pytest
from controls.thumbler import Thumbler
from devices.smalta import create_smalta_device
from devices.rls_onc import create_rls_device


@pytest.fixture(scope='module', autouse=True)
def display():
    pygame.init()
    pygame.display.set_mode((1600, 800))
    yield
    pygame.quit()


@pytest.mark.parametrize('factory', [create_smalta_device, create_rls_device])
def test_registered_switches_keep_geometry_and_mounting_point(factory):
    device = factory()
    for switch in device.elements:
        if not isinstance(switch, Thumbler):
            continue
        rect = switch.rect.copy()
        assert switch.rendered_on.get_size() == rect.size
        assert switch.rendered_off.get_size() == rect.size
        # Shared mounting nut is registered at the centre of the state canvas.
        for image in (switch.rendered_on, switch.rendered_off):
            assert image.get_at((rect.width // 2, rect.height // 2)).a > 0
        for value in (0, 1, 0):
            switch.set_value(value, trigger_dependencies=False)
            switch.draw(pygame.Surface((1600, 800)))
            assert switch.rect == rect


def test_channel_switches_are_horizontal_and_clear_of_lights():
    device = create_smalta_device()
    for channel in range(1, 5):
        switch = device.get_element_by_name(f'lo01p_thumbler_{channel}channel')
        assert switch.rect.width > switch.rect.height
        for element in device.get_elements_for_page(switch.page_key):
            if hasattr(element, 'panel_artwork'):
                assert not switch.rect.colliderect(element.rect)


def test_modulation_switches_leave_legends_unobscured():
    device = create_smalta_device()
    for name in ('lo01k_modulation_13channel', 'lo01k_modulation_24channel'):
        switch = device.get_element_by_name(name)
        assert switch.rect.top >= 320
        assert switch.rect.bottom < 400


def test_rls_screen_is_inside_crt_and_photo_knobs_are_visible():
    device = create_rls_device()
    screen = device.get_element_by_name('c165_oscilloscope')
    assert screen.rect == pygame.Rect(357, 97, 380, 300)
    for name in ('cps_wheel_noise', 'cps_wheel_signal_noise'):
        wheel = device.get_element_by_name(name)
        assert wheel.base_surf.get_bounding_rect().width > 60
        assert wheel.base_surf.get_size() == wheel.rect.size
