"""UI integrity regressions: prove the checker detects the reported defects."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
from types import SimpleNamespace
import pygame
import pytest
from config import CANVAS_WIDTH, CANVAS_HEIGHT
from core.algorithm_service import ActionName
from devices.smalta import create_smalta_device, get_smalta_algorithms
from devices.rls_onc import create_rls_device, get_rls_algorithms
from ui.interface_integrity import check_interface
from ui.hint_renderer import HintRenderer
from ui.plate_renderer import speech_bubble_layout, get_pil_font


@pytest.fixture(autouse=True)
def display():
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()


@pytest.mark.parametrize('factory,algorithms', [
    (create_smalta_device, get_smalta_algorithms),
    (create_rls_device, get_rls_algorithms),
])
def test_interface_is_complete(factory, algorithms):
    report = check_interface(factory(), algorithms())
    assert report['ok'], report['errors']


@pytest.mark.parametrize('defect,expected', [
    ('hidden', 'Invisible state 0'),
    ('shifted', 'Reference geometry mismatch'),
    ('hitbox', 'Invalid hit box'),
    ('missing', 'Missing reference control'),
])
def test_integrity_detects_broken_control(defect, expected):
    device = create_smalta_device()
    button = device.get_element_by_name('lo01p_button_control')
    if defect == 'hidden':
        button._img_off = pygame.Surface(button.rect.size, pygame.SRCALPHA)
    elif defect == 'shifted':
        button.pos_left += 10
        button.rect.x += 10
    elif defect == 'hitbox':
        button.rect.x += 10
    elif defect == 'missing':
        device.elements.remove(button)
    report = check_interface(device)
    assert not report['ok']
    assert any(expected in error for error in report['errors'])


@pytest.mark.parametrize('text', [
    'Установите данный тумблер в положение «ВКЛЮЧЕНО».',
    'Переведите тумблер в положение I канала и дождитесь включения индикатора.',
    'ПРОВЕРКА' * 40,
])
def test_hint_font_metrics_and_render(text):
    font = get_pil_font(18, bold=True)
    info = '(Кликните по органу или нажмите Пробел)'
    lines, width, height = speech_bubble_layout(text, info)
    assert all(font.getlength(line) <= width - 24 for line in lines)
    assert get_pil_font(12, italic=True).getlength(info) <= width - 24
    if ' ' in text:
        assert ' '.join(lines) == text
    # Exercise actual bubble rendering at every canvas corner.
    renderer = HintRenderer()
    action = SimpleNamespace(hint_text=text, name=ActionName.INFO)
    for x, y in ((0, 0), (1500, 0), (0, 800), (1500, 800)):
        target = SimpleNamespace(width=50, height=50, pos_left=x, pos_top=y)
        image = pygame.Surface((CANVAS_WIDTH, CANVAS_HEIGHT), pygame.SRCALPHA)
        renderer._draw_direct_bubble(image, target, action, 0, 0.5)
        assert image.get_bounding_rect().width


def test_panel_captions_unchanged_when_off():
    device = create_smalta_device()
    light = device.get_element_by_name('lo01p_simulator')
    image = device.page_backgrounds[light.page_key].copy()
    before = pygame.image.tobytes(image.subsurface(light.rect), 'RGBA')
    light.value = 0
    light.draw(image)
    assert pygame.image.tobytes(image.subsurface(light.rect), 'RGBA') == before
    light.value = 1
    light.draw(image)
    assert pygame.image.tobytes(image.subsurface(light.rect), 'RGBA') != before


def test_released_button_can_be_clicked_and_returns():
    device = create_smalta_device()
    button = device.get_element_by_name('lo01p_button_control')
    image = pygame.Surface((CANVAS_WIDTH, CANVAS_HEIGHT), pygame.SRCALPHA)
    button.draw(image)
    idle = pygame.image.tobytes(image.subsurface(button.rect), 'RGBA')
    assert image.get_bounding_rect().width > 0
    assert button.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                               button=1, pos=button.rect.center))
    button.draw(image)
    assert pygame.image.tobytes(image.subsurface(button.rect), 'RGBA') != idle
    button._press_release_time = 0
    button.update(300)
    assert not button._is_pressed
    image.fill((0, 0, 0, 0))
    button.draw(image)
    assert pygame.image.tobytes(image.subsurface(button.rect), 'RGBA') == idle
