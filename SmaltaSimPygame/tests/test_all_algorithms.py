# Complete every built-in station algorithm at the tracker boundary.
# IDLE outputs are supplied explicitly; hardware timer behavior has separate tests.
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from core.algorithm_service import ActionName, StepTracker
from core.timer_service import TimerService
from devices.smalta import create_smalta_device, get_smalta_algorithms
from devices.rls_onc import create_rls_device, get_rls_algorithms
from devices.sorbtia import create_sorbtia_device, get_sorbtia_algorithms
from devices.fasol import create_fasol_device, get_fasol_algorithms
from devices.bereza import create_bereza_device, get_bereza_algorithms
from devices.azalia import create_azalia_device, get_azalia_algorithms

CASES = [
    pytest.param(factory, algorithm, id=f"{factory.__name__}-{index}")
    for factory, algorithms in [
        (create_smalta_device, get_smalta_algorithms),
        (create_rls_device, get_rls_algorithms),
        (create_sorbtia_device, get_sorbtia_algorithms),
        (create_fasol_device, get_fasol_algorithms),
        (create_bereza_device, get_bereza_algorithms),
        (create_azalia_device, get_azalia_algorithms),
    ]
    for index, algorithm in enumerate(algorithms())
]


@pytest.mark.parametrize("factory,algorithm", CASES)
def test_all_native_algorithms_complete(factory, algorithm):
    pygame.init()
    pygame.display.set_mode((1280, 720))
    TimerService.get_instance().reset()
    device = factory()
    device.reset_all_elements(algorithm)
    tracker = StepTracker(algorithm, device)
    device.step_tracker = tracker
    # Wait states model asynchronous hardware outputs; click states are user input.
    # Fetch the current action each time because satisfied IDLEs can auto-advance.
    for _ in range(tracker.total_steps + 1):
        action = tracker.get_current_expected_action()
        if action is None:
            break
        element = device.get_element_by_name(action.parent_element_name)
        if element:
            element.set_value(action.expected_value)
        if action.name == ActionName.IDLE:
            assert tracker.check_idle_advancement()
        else:
            result = tracker.on_action(action.name, action.parent_element_name, action.expected_value)
            assert result.is_valid_step, result.message
    assert tracker.current_step_idx == tracker.total_steps
    assert tracker.get_score()["pct_ethalon"] == 1.0
    TimerService.get_instance().reset()
