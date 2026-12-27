"""Integration verification of actual PyInstaller artifacts."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import traceback
import urllib.request

from PIL import Image

BASE = Path(__file__).resolve().parent


def request(base, path, payload=None, raw=None):
    data = raw if raw is not None else (
        json.dumps(payload).encode("utf-8") if payload is not None else None)
    req = urllib.request.Request(base + path, data=data,
                                 headers={"Connection": "close", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as response:
        body = response.read()
        return json.loads(body) if "application/json" in response.headers.get("Content-Type", "") else body


def stop(process):
    if process.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=20)
        else:
            process.terminate()
        process.wait(timeout=20)


def verify_server(executable, output):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="vkm-server-check-") as temp:
        import shutil
        local_executable = Path(temp) / "TeacherServer.exe"
        shutil.copy2(executable, local_executable)
        data_dir = Path(temp) / "exam_data"
        env = dict(os.environ)
        env.pop("VKM_EXAM_DATA_DIR", None)
        log = (output / "teacher-process.log").open("w")
        def start():
            process = subprocess.Popen([str(local_executable), str(port), "--no-browser"],
                                       cwd=temp, env=env, stdout=log, stderr=log)
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Teacher server exited; see teacher-process.log")
                try:
                    if request(base, "/api/ping")["status"] == "ok":
                        return process
                except (OSError, ValueError):
                    time.sleep(0.2)
            stop(process)
            raise TimeoutError("Teacher server did not become ready")
        process = start()
        try:
            assert b"<html" in request(base, "/").lower()
            login = request(base, "/api/students/login", {"full_name": "Release verification",
                            "group": "TEST", "pc_name": "AUTOTEST", "device_name": "Smalta",
                            "algorithm_name": "Preparation", "total_steps": 18})
            sid = login["student_id"]
            path = f"/api/students/{sid}"
            assert request(base, "/api/students")["students"][0]["status"] == "WAITING"
            request(base, path + "/command", {"command": "START_EXAM"})
            beat = request(base, path + "/heartbeat", {"completed_steps": 4, "progress_pct": 0.25})
            assert any(c["type"] == "START_EXAM" for c in beat["commands"])
            request(base, path + "/event", {"event_type": "MISTAKE", "message": "test", "is_mistake": True})
            assert request(base, path + "/events")["events"][-1]["is_mistake"]
            image = io.BytesIO()
            Image.new("RGB", (80, 60), "green").save(image, "JPEG")
            jpeg = image.getvalue()
            shot = request(base, path + "/screenshot", raw=jpeg)["url"]
            assert request(base, shot) == jpeg
            assert list((data_dir / "screenshots").rglob("*.jpg")), "Evidence stored in wrong folder"
            request(base, "/api/exam/stop_all", {})
            assert request(base, "/api/students")["students"][0]["status"] == "STOPPED"
            request(base, path + "/event", {"event_type": "FINISH", "details": {"score": 5}})
            assert request(base, "/api/students")["students"][0]["score"] == 5
            assert b"Release verification" in request(base, "/api/export/csv")
            stop(process)
            process = start()
            assert request(base, shot) == jpeg, "Screenshot lost after frozen server restart"
            return {"ok": True, "checks": ["dashboard", "register", "start", "heartbeat",
                    "mistake", "screenshot upload/download", "stop", "finish", "CSV",
                    "screenshot persistence after restart"]}
        finally:
            stop(process)
            log.close()
            # The one-file bootloader's child can release its image slightly later
            # than the parent handle. Wait before TemporaryDirectory removes it.
            for attempt in range(50):
                try:
                    local_executable.unlink(missing_ok=True)
                    break
                except PermissionError:
                    if attempt == 49:
                        raise
                    time.sleep(0.2)


def verify_normal_launch(executable):
    """Start the ordinary event loop and close its real SDL window via WM_CLOSE."""
    import ctypes
    user32 = ctypes.windll.user32
    def windows():
        result = {}
        callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def visit(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                title = ctypes.create_unicode_buffer(512)
                user32.GetWindowTextW(hwnd, title, 512)
                if "Vkm.ComplexSim" in title.value:
                    result[hwnd] = title.value
            return True
        callback = callback_type(visit)
        user32.EnumWindows(callback, 0)
        return result
    existing = set(windows())
    with tempfile.TemporaryDirectory(prefix="vkm-normal-launch-") as cwd:
        process = subprocess.Popen([str(executable)], cwd=cwd)
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError(f"Client exited before opening a window: {process.returncode}")
                created = set(windows()) - existing
                if created:
                    # Allow several seconds of the real menu event/render loop.
                    time.sleep(2)
                    user32.PostMessageW(ctypes.c_void_p(next(iter(created))), 0x0010, 0, 0)
                    assert process.wait(timeout=30) == 0
                    return {"ok": True, "normal_window_open_and_close": True}
                time.sleep(0.2)
            raise TimeoutError("Ordinary client window did not appear")
        finally:
            stop(process)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="release-verification")
    args = parser.parse_args()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {"ok": False, "clients": [], "artifacts": []}
    try:
        for relative, label, headless in [
            ("dist/SmaltaSim/SmaltaSim.exe", "folder", True),
            ("dist/SmaltaSim.exe", "standalone", True),
            ("dist/SmaltaSim.exe", "standalone-native-window", False),
        ]:
            executable = BASE / relative
            path = output / f"{label}.json"
            path.unlink(missing_ok=True)
            command = [str(executable), "--self-test", "--report", str(path)]
            if headless:
                command.append("--headless")
            with tempfile.TemporaryDirectory(prefix="vkm-client-check-") as cwd:
                with (output / f"{label}-process.log").open("w") as log:
                    result = subprocess.run(command, cwd=cwd, stdout=log, stderr=log, timeout=180)
            check = json.loads(path.read_text(encoding="utf-8"))
            assert result.returncode == 0 and check["ok"] and check["frozen"], check
            report["clients"].append({"variant": label, **check})
        report["normal_launches"] = [verify_normal_launch(BASE / path) for path in
                                     ("dist/SmaltaSim/SmaltaSim.exe", "dist/SmaltaSim.exe")]
        report["server"] = verify_server(BASE / "dist/TeacherServer.exe", output)
        for relative in ["dist/SmaltaSim/SmaltaSim.exe", "dist/SmaltaSim.exe", "dist/TeacherServer.exe"]:
            path = BASE / relative
            report["artifacts"].append({"path": str(path), "bytes": path.stat().st_size,
                                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        report["ok"] = True
    except Exception:
        report["error"] = traceback.format_exc()
    (output / "executables.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
