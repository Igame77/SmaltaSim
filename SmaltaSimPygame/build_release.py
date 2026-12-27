import os
import shutil
import subprocess
import sys
from pathlib import Path
import zipfile

BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR / "dist"
BUILD_DIR = BASE_DIR / "build"
ASSETS_DIR = BASE_DIR / "assets"
ICON_PATH = ASSETS_DIR / "logo.ico"
ROOT_DIR = BASE_DIR.parent

def clean():
    print("--- Очистка каталогов сборки ---")
    if sys.platform == "win32":
        try:
            subprocess.run(["taskkill", "/F", "/IM", "SmaltaSim.exe"], capture_output=True)
            subprocess.run(["taskkill", "/F", "/IM", "TeacherServer.exe"], capture_output=True)
            subprocess.run(["taskkill", "/F", "/IM", "SmaltaSimStandalone.exe"], capture_output=True)
        except Exception:
            pass
    for d in [BUILD_DIR, DIST_DIR]:
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)
    for spec in BASE_DIR.glob("*.spec"):
        spec.unlink(missing_ok=True)

def check_prerequisites():
    try:
        import PIL
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("[!] Pillow (PIL) не найден в текущем Python окружении. Установка...")
        subprocess.run([sys.executable, "-m", "pip", "install", "Pillow>=10.0.0"], check=True)

def build_exe():
    # Prevent packaging an interface that fails the same checks as the EXE.
    check_report = BASE_DIR / "release-verification" / "prebuild-interface.json"
    subprocess.run([sys.executable, str(BASE_DIR / "main.py"), "--self-test",
                    "--headless", "--report", str(check_report)],
                   cwd=str(BASE_DIR), check=True)
    check_prerequisites()
    print("--- 1. Сборка onedir сборки для ZIP-архива ---")
    cmd_onedir = [
        sys.executable,
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name", "SmaltaSim",
        "--icon", str(ICON_PATH),
        "--add-data", f"{ASSETS_DIR};assets",
        "--collect-all", "pygame",
        "--collect-all", "PIL",
        "--copy-metadata", "Pillow",
        "--hidden-import", "pygame",
        "--hidden-import", "PIL",
        str(BASE_DIR / "main.py")
    ]
    print("Выполнение команды:", " ".join(cmd_onedir))
    subprocess.run(cmd_onedir, cwd=str(BASE_DIR), check=True)

    print("--- 2. Сборка единого портативного EXE-файла (onefile) ---")
    cmd_onefile = [
        sys.executable,
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onefile",
        "--name", "SmaltaSimStandalone",
        "--icon", str(ICON_PATH),
        "--add-data", f"{ASSETS_DIR};assets",
        "--collect-all", "pygame",
        "--collect-all", "PIL",
        "--copy-metadata", "Pillow",
        "--hidden-import", "pygame",
        "--hidden-import", "PIL",
        str(BASE_DIR / "main.py")
    ]
    print("Выполнение команды:", " ".join(cmd_onefile))
    subprocess.run(cmd_onefile, cwd=str(BASE_DIR), check=True)

    onefile_exe = DIST_DIR / "SmaltaSimStandalone.exe"
    target_root_exe = ROOT_DIR / "SmaltaSim.exe"
    target_dist_exe = DIST_DIR / "SmaltaSim.exe"
    if not onefile_exe.is_file():
        raise FileNotFoundError(f"Standalone EXE was not generated: {onefile_exe}")
    shutil.copy2(onefile_exe, target_root_exe)
    shutil.copy2(onefile_exe, target_dist_exe)
    print(f"Автономный EXE скопирован в: {target_root_exe} ({target_root_exe.stat().st_size / (1024*1024):.2f} МБ)")

    print("--- 3. Сборка автономного TeacherServer.exe для преподавателя ---")
    cmd_teacher = [
        sys.executable,
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--name", "TeacherServer",
        str(BASE_DIR / "teacher_server.py")
    ]
    print("Выполнение команды:", " ".join(cmd_teacher))
    subprocess.run(cmd_teacher, cwd=str(BASE_DIR), check=True)

    teacher_exe = DIST_DIR / "TeacherServer.exe"
    target_teacher_exe = ROOT_DIR / "TeacherServer.exe"
    if not teacher_exe.is_file():
        raise FileNotFoundError(f"Teacher server was not generated: {teacher_exe}")
    shutil.copy2(teacher_exe, target_teacher_exe)
    print(f"Сервер преподавателя скопирован в: {target_teacher_exe} ({target_teacher_exe.stat().st_size / (1024*1024):.2f} МБ)")

def package_zip(version="v2.3.0"):
    print("--- 4. Создание релизного ZIP-архива для GitHub ---")
    out_folder = DIST_DIR / "SmaltaSim"
    if not out_folder.exists():
        raise FileNotFoundError(f"Каталог сборки не найден: {out_folder}")

    # Copy README, TeacherServer, and assets to distribution folder
    shutil.copy2(BASE_DIR / "README.md", out_folder / "README.md")
    shutil.copy2(BASE_DIR / "VERIFICATION.md", out_folder / "VERIFICATION.md")
    shutil.copy2(BASE_DIR / "UI_INTEGRITY.md", out_folder / "UI_INTEGRITY.md")
    shutil.copy2(BASE_DIR / "RELEASE_NOTES.md", out_folder / "RELEASE_NOTES.md")
    shutil.copy2(BASE_DIR / "KNOWN_VISUAL_ISSUES.md", out_folder / "KNOWN_VISUAL_ISSUES.md")

    teacher_exe = DIST_DIR / "TeacherServer.exe"
    if teacher_exe.exists():
        shutil.copy2(teacher_exe, out_folder / "TeacherServer.exe")

    dest_assets = out_folder / "assets"
    if not dest_assets.exists():
        shutil.copytree(ASSETS_DIR, dest_assets)

    zip_filename = DIST_DIR / f"SmaltaSim-{version}-windows-x64.zip"
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(out_folder):
            for file in files:
                abs_path = Path(root) / file
                rel_path = Path("SmaltaSim") / abs_path.relative_to(out_folder)
                zf.write(abs_path, rel_path)

    print(f"Релизный архив готов: {zip_filename} ({zip_filename.stat().st_size / (1024*1024):.2f} МБ)")
    return zip_filename

if __name__ == "__main__":
    clean()
    build_exe()
    package_zip("v2.3.0")
    print("--- Сборка успешно завершена! ---")
