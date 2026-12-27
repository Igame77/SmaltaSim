"""Repeatable smoke checks shared by source and frozen Windows clients."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback


def run_self_test(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--report", required=True)
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args(argv)
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    import pygame
    from config import ApplicationMode
    from main import SimulatorApp
    from core.algorithm_service import ActionName, StepTracker
    from core.quiz_engine import QuizBank, QuizSession
    from core.timer_service import TimerService
    from controls.thumbler import Thumbler
    from controls.big_button import BigButton
    from controls.knobs import RotateStepWheel
    from devices.smalta import create_smalta_device, get_smalta_algorithms
    from devices.rls_onc import create_rls_device, get_rls_algorithms
    from devices.sorbtia import create_sorbtia_device, get_sorbtia_algorithms
    from devices.fasol import create_fasol_device, get_fasol_algorithms
    from devices.bereza import create_bereza_device, get_bereza_algorithms
    from devices.azalia import create_azalia_device, get_azalia_algorithms

    report_path = Path(args.report).resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {"ok": False, "frozen": bool(getattr(sys, "frozen", False)),
              "executable": sys.executable, "devices": [], "quizzes": []}
    try:
        app = SimulatorApp()
        app.draw()
        pygame.display.flip()
        factories = [
            (create_smalta_device, get_smalta_algorithms),
            (create_rls_device, get_rls_algorithms),
            (create_sorbtia_device, get_sorbtia_algorithms),
            (create_fasol_device, get_fasol_algorithms),
            (create_bereza_device, get_bereza_algorithms),
            (create_azalia_device, get_azalia_algorithms),
        ]
        for factory, algorithms in factories:
            device = factory()
            from ui.interface_integrity import check_interface
            integrity = check_interface(device, algorithms(), report_path.parent / 'interface-panels')
            report.setdefault('interface_integrity', []).append(integrity)
            assert integrity['ok'], integrity['errors']
            checked = 0
            for mode in ApplicationMode:
                app.mode = mode
                for algorithm in algorithms():
                    TimerService.get_instance().reset()
                    app.start_simulation(device, algorithm)
                    for page in device.pages:
                        device.current_page_key = page
                        app.draw()
                        pygame.display.flip()
                        pygame.event.pump()
                        checked += 1
                    for action in algorithm.actions:
                        if action.parent_element_name:
                            assert device.get_element_by_name(action.parent_element_name), (
                                device.name, action.parent_element_name)
            # Exercise actual mouse handling and both rendered switch/button states.
            for element in device.elements:
                if isinstance(element, (Thumbler, BigButton, RotateStepWheel)):
                    device.current_page_key = element.page_key
                    element.is_enabled = True
                    before = element.rect.copy()
                    element.handle_event(pygame.event.Event(
                        pygame.MOUSEBUTTONDOWN, button=1, pos=before.center))
                    device.draw(app.screen)
                    element.handle_event(pygame.event.Event(
                        pygame.MOUSEBUTTONUP, button=1, pos=before.center))
                    assert element.rect == before
            if device.name == "LO01_Smalta":
                app.mode = ApplicationMode.TRAINING
                app.start_simulation(device, algorithms()[0])
                for page in device.pages:
                    device.current_page_key = page
                    app.draw()
                    pygame.image.save(app.screen, str(report_path.parent / f"smalta_{page.name}.png"))
            completed = 0
            for algorithm in algorithms():
                TimerService.get_instance().reset()
                device.reset_all_elements(algorithm)
                tracker = StepTracker(algorithm, device)
                device.step_tracker = tracker
                for _ in range(tracker.total_steps + 1):
                    action = tracker.get_current_expected_action()
                    if action is None:
                        break
                    element = device.get_element_by_name(action.parent_element_name)
                    if element is not None:
                        element.set_value(action.expected_value)
                    if action.name == ActionName.IDLE:
                        assert tracker.check_idle_advancement()
                    else:
                        result = tracker.on_action(action.name, action.parent_element_name,
                                                   action.expected_value)
                        assert result.is_valid_step, result.message
                assert tracker.current_step_idx == tracker.total_steps
                assert tracker.get_score()["pct_ethalon"] == 1.0
                completed += 1
            report["devices"].append({"name": device.name, "pages": len(device.pages),
                                      "algorithms": len(algorithms()), "renders": checked,
                                      "completed_algorithms": completed})
        for test_id in QuizBank.get_all_tests():
            session = QuizSession(test_id)
            for index, question in enumerate(session.questions):
                session.current_idx = index
                session.select_answer(question.correct_idx)
            assert session.finish_quiz().score_percent == 100.0
            report["quizzes"].append(test_id)
        TimerService.get_instance().reset()
        report["ok"] = True
    except Exception:
        report["error"] = traceback.format_exc()
    finally:
        pygame.quit()
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if report["ok"] else 1
