"""Calibrated station artwork; input/dependency logic lives in device factories."""
import pygame
from config import Assets
from controls.panel_artwork import registered_toggle, photographic_lamp, set_rect
from controls.thumbler import Thumbler
from controls.knobs import RotateStepWheel, PotWheel
from controls.big_button import BigButton
from controls.lightbox import Lightbox


def calibrate_smalta(device):
    from devices.smalta_layout import apply_layout
    from controls.textures import load_texture
    # Work only on device-instance surfaces, never global/shared caches.
    for e in device.elements:
        apply_layout(e)
        if isinstance(e, Thumbler):
            pivot = e.rect.center
            horizontal = e.name.startswith('lo01p_thumbler_') and e.name.endswith('channel')
            if e.name.startswith('lo01p_'):
                size = e.rect.size
            else:
                size = (28, 54)
            registered_toggle(e, pivot, size=size, horizontal=horizontal)
        elif isinstance(e, BigButton):
            e.set_textures(Assets.SMALTA_BUTTON_ON, Assets.SMALTA_BUTTON_OFF)
        elif isinstance(e, RotateStepWheel):
            e.set_texture(Assets.SMALTA_STEP_WHEEL)
            # The dial has OFF, I, II, III, IV along a clockwise arc.
            e.state_angles = (-65, -32, 0, 32, 65)
        elif isinstance(e, PotWheel):
            e.base_surf = load_texture(Assets.SMALTA_BRIGHTNESS, (e.width, e.height))
        elif isinstance(e, Lightbox):
            e.panel_artwork = device.page_backgrounds[e.page_key].subsurface(e.rect).copy()
    # The modulation toggles belong below the channel legends, not over them.
    for name, pivot in [('lo01k_modulation_13channel', (1174, 348)),
                        ('lo01k_modulation_24channel', (1276, 348))]:
        registered_toggle(device.get_element_by_name(name), pivot, size=(26, 50))
    # Lamps use their panel's own metal bezel, not a generic oversized lens.
    for name, pivot, radius in [('lo01r_lamp_network_27v', (868, 196), 13),
                                 ('lo01r_lamp_equal', (820, 334), 13),
                                 ('lo01r_lamp_+10v', (907, 337), 13),
                                 ('lo01r_lamp_heating', (865, 620), 13)]:
        e = device.get_element_by_name(name)
        photographic_lamp(e, device.page_backgrounds[e.page_key], pivot, radius)


def calibrate_rls(device):
    """Use original sprites on the original photos; never add fictitious controls."""
    for name, pivot in [('station_thumbler_speed', (684, 550)),
                        ('station_thumbler_direction', (768, 550))]:
        registered_toggle(device.get_element_by_name(name), pivot, (30, 60), original=True)
    # Empty sockets in the source photo must not be cropped as if they were knobs.
    # Reuse the transparent original simulator sprites at the dial centres.
    for name, pivot, radius in [
        ('cps_wheel_noise', (618, 689), 47),
        ('cps_wheel_signal_noise', (884, 689), 47),
        ('g515_wheel_timeshift', (535, 350), 24),
        ('g515_wheel_repetition_rate', (796, 350), 24),
        ('g515_wheel_amplitude_measurement', (1058, 350), 24),
        ('g515_wheel_impulse_amplitude', (1272, 420), 23),
    ]:
        e = device.get_element_by_name(name)
        e.base_surf = pygame.transform.smoothscale(e.base_surf, (radius * 2, radius * 2))
        set_rect(e, (pivot[0] - radius, pivot[1] - radius, radius * 2, radius * 2))
    # Discrete switches are original cut-out sprites, not round Smalta toggles.
    for name, pivot, radius in [
        ('cps_stepwheel_noisetype', (494, 347), 31),
        ('cps_stepwheel_generator_mode', (782, 286), 31),
        ('cps_stepwheel_blocking_generator_mode', (1117, 342), 31),
    ]:
        e = device.get_element_by_name(name)
        set_rect(e, (pivot[0] - radius, pivot[1] - radius, radius * 2, radius * 2))
        e.set_texture(Assets.STEP_WHEEL)
    # Centre the interference sector on the CRT axis, not on the old crop.
    set_rect(device.get_element_by_name('radar_noise'), (650, 185, 300, 300))
    e = device.get_element_by_name('c165_oscilloscope')
    set_rect(e, (357, 97, 380, 300))
    # Three mutually exclusive contacts on the sweep selector remain separate.
    for i, name in enumerate(('c165_thumbler_scanmode_1', 'c165_thumbler_scanmode_0_1',
                              'c165_thumbler_scanmode_X')):
        registered_toggle(device.get_element_by_name(name), (961 + i * 30, 146),
                          (22, 44), original=True)
    e = device.get_element_by_name('g515_lamp_amplitude_indicator')
    photographic_lamp(e, device.page_backgrounds[e.page_key], (1264, 258), 11)
