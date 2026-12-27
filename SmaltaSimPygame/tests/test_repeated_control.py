

from core.algorithm_service import Action, ActionName, Algorithm, StepTracker
from core.element_base import ElementBase
from devices.device_base import DeviceBase


def test_later_wheel_transition_allows_intermediate_values():
    device = DeviceBase("test", "test", [0], 0)
    wheel = ElementBase("wheel", 0, 0, 0)
    device.add_element(wheel)
    algorithm = Algorithm("repeat", {}, {}, [
        Action(ActionName.CLICK, "wheel", expected_value=1),
        Action(ActionName.CLICK, "wheel", expected_value=4),
    ])
    tracker = StepTracker(algorithm, device)
    wheel.set_value(1)
    assert tracker.on_action(ActionName.CLICK, "wheel", 1).is_valid_step
    for value in (2, 3):
        wheel.set_value(value)
        result = tracker.on_action(ActionName.CLICK, "wheel", value)
        assert not result.is_mistake
        assert tracker.current_step_idx == 1
    wheel.set_value(4)
    assert tracker.on_action(ActionName.CLICK, "wheel", 4).is_valid_step
    assert tracker.current_step_idx == 2
