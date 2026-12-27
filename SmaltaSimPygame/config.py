import sys
from pathlib import Path
from enum import Enum

if getattr(sys, "frozen", False):
    # Running in a PyInstaller bundle
    if hasattr(sys, "_MEIPASS"):
        BASE_DIR = Path(sys._MEIPASS)
    else:
        BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

if (BASE_DIR / "assets").exists():
    ASSETS_DIR = BASE_DIR / "assets"
elif (BASE_DIR / "_internal" / "assets").exists():
    ASSETS_DIR = BASE_DIR / "_internal" / "assets"
elif (Path(sys.executable).resolve().parent / "assets").exists():
    ASSETS_DIR = Path(sys.executable).resolve().parent / "assets"
elif (Path(sys.executable).resolve().parent / "_internal" / "assets").exists():
    ASSETS_DIR = Path(sys.executable).resolve().parent / "_internal" / "assets"
else:
    ASSETS_DIR = BASE_DIR / "assets"

# Screen and Canvas Dimensions
CANVAS_WIDTH = 1600
CANVAS_HEIGHT = 800
NAVBAR_HEIGHT = 70

SCREEN_WIDTH = CANVAS_WIDTH
SCREEN_HEIGHT = CANVAS_HEIGHT + NAVBAR_HEIGHT

FPS = 60

# Colors
COLOR_BG = (35, 39, 42)
COLOR_PANEL = (45, 52, 58)
COLOR_NAVBAR = (28, 32, 36)
COLOR_NAVBAR_BORDER = (60, 70, 80)
COLOR_BUTTON = (50, 60, 70)
COLOR_BUTTON_HOVER = (70, 85, 100)
COLOR_BUTTON_ACTIVE = (35, 45, 55)
COLOR_BUTTON_BORDER = (90, 105, 120)

COLOR_TEXT = (235, 240, 245)
COLOR_TEXT_DIM = (160, 170, 180)
COLOR_ACCENT = (0, 180, 216)
COLOR_SUCCESS = (46, 204, 113)
COLOR_WARNING = (243, 156, 18)
COLOR_DANGER = (231, 76, 60)

# Indicator Colors
COLOR_LIME = (50, 220, 50)
COLOR_ORANGE = (255, 140, 0)
COLOR_DARK_GREEN = (20, 80, 20)

class ApplicationMode(Enum):
    TRAINING = "Обучение"
    EXAMINE = "Экзамен"
    TESTING = "Тестирование"

# Asset Paths
class Assets:
    BG_MAIN = ASSETS_DIR / "Backgrounds" / "background.jpg"
    
    # Smalta backgrounds
    SMALTA_LO01P = ASSETS_DIR / "Smalta" / "Backgrounds" / "LO01P.png"
    SMALTA_LO01R = ASSETS_DIR / "Smalta" / "Backgrounds" / "LO01R.png"
    SMALTA_LO01I_LO01K = ASSETS_DIR / "Smalta" / "Backgrounds" / "LO01I_LO01K.png"
    
    SMALTA_CONTROLS = ASSETS_DIR / "Smalta" / "Controls"
    SMALTA_TOGGLE_ON = SMALTA_CONTROLS / "ToggleOn.png"
    SMALTA_TOGGLE_OFF = SMALTA_CONTROLS / "ToggleOff.png"
    SMALTA_LEVER_ON = SMALTA_CONTROLS / "LeverOn.png"
    SMALTA_LEVER_OFF = SMALTA_CONTROLS / "LeverOff.png"
    SMALTA_PANEL_LEVER_ON = SMALTA_CONTROLS / "PanelLeverOn.png"
    SMALTA_PANEL_LEVER_OFF = SMALTA_CONTROLS / "PanelLeverOff.png"
    SMALTA_BRIGHTNESS = SMALTA_CONTROLS / "Brightness.png"
    SMALTA_CREAM_TOGGLE = SMALTA_CONTROLS / "CreamToggle.png"
    SMALTA_BUTTON_ON = SMALTA_CONTROLS / "ButtonOn.png"
    SMALTA_BUTTON_OFF = SMALTA_CONTROLS / "ButtonOff.png"
    SMALTA_STEP_WHEEL = SMALTA_CONTROLS / "StepWheel.png"

    # RLS ONC backgrounds
    RLS_STATION = ASSETS_DIR / "RlsOnc" / "Backgrounds" / "rls_onc_station.jpg"
    RLS_CPS = ASSETS_DIR / "RlsOnc" / "Backgrounds" / "rls_onc_controlpanelsim.jpg"
    RLS_G5_15 = ASSETS_DIR / "RlsOnc" / "Backgrounds" / "rls_onc_g5_15.jpg"
    RLS_RADAR = ASSETS_DIR / "RlsOnc" / "Backgrounds" / "rls_onc_radar.jpg"
    RLS_C1_65 = ASSETS_DIR / "RlsOnc" / "Backgrounds" / "rls_onc_c1_65.jpg"

    # Sorbtia backgrounds
    SORBTIA_KPA = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "kpa_bg.png"
    SORBTIA_PN_OMEGA = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "pn_omega_bg.png"
    SORBTIA_PN_PV = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "pn_pv_bg.png"
    SORBTIA_UBP = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "ubp_bg.png"
    SORBTIA_G5_54 = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "g5_54_bg.png"
    SORBTIA_G4_82 = ASSETS_DIR / "Sorbtia" / "Backgrounds" / "g4_82_bg.png"

    # Fasol backgrounds
    FASOL_PU = ASSETS_DIR / "Fasol" / "Backgrounds" / "fasol_pu.png"
    FASOL_B2 = ASSETS_DIR / "Fasol" / "Backgrounds" / "fasol_b2.png"
    FASOL_C4_60 = ASSETS_DIR / "Fasol" / "Backgrounds" / "fasol_c4_60.png"
    FASOL_M3_1A = ASSETS_DIR / "Fasol" / "Backgrounds" / "fasol_m3_1a.png"

    # Bereza backgrounds
    BEREZA_INDICATOR = ASSETS_DIR / "Bereza" / "Backgrounds" / "bereza_indicator.png"
    BEREZA_CONTROL = ASSETS_DIR / "Bereza" / "Backgrounds" / "bereza_control.png"

    # Azalia backgrounds
    AZALIA_CONTROL = ASSETS_DIR / "Azalia" / "Backgrounds" / "azalia_control.png"
    AZALIA_TX = ASSETS_DIR / "Azalia" / "Backgrounds" / "azalia_tx.png"
    
    # Controls
    THUMBLER_ON = ASSETS_DIR / "ThumblerOn.png"
    THUMBLER_OFF = ASSETS_DIR / "ThumblerOff.png"
    BIG_BUTTON_ON = ASSETS_DIR / "BigButtonOn.png"
    BIG_BUTTON_OFF = ASSETS_DIR / "BigButtonOff.png"
    LAMP_ON = ASSETS_DIR / "LampOn.png"
    LAMP_OFF = ASSETS_DIR / "LampOff.png"
    STEP_WHEEL = ASSETS_DIR / "StepWheel.png"
    WHEEL = ASSETS_DIR / "Wheel.png"
    WHEEL_FLAT = ASSETS_DIR / "WheelFlat.png"
    WHEEL_POINT = ASSETS_DIR / "WheelPoint.png"
    TROLL_FACE = ASSETS_DIR / "TrollFace.png"

    # UI Image Plates
    UI_HEADER_PLATE = ASSETS_DIR / "ui" / "header_plate.png"
    UI_DEVICES_PANEL = ASSETS_DIR / "ui" / "devices_panel_plate.png"
    UI_BTN_TRAINING_NORM = ASSETS_DIR / "ui" / "menu_btn_training_normal.png"
    UI_BTN_TRAINING_HOV = ASSETS_DIR / "ui" / "menu_btn_training_hover.png"
    UI_BTN_EXAM_NORM = ASSETS_DIR / "ui" / "menu_btn_exam_normal.png"
    UI_BTN_EXAM_HOV = ASSETS_DIR / "ui" / "menu_btn_exam_hover.png"
    UI_BTN_INFO_NORM = ASSETS_DIR / "ui" / "menu_btn_info_normal.png"
    UI_BTN_INFO_HOV = ASSETS_DIR / "ui" / "menu_btn_info_hover.png"
    UI_BTN_EXIT_NORM = ASSETS_DIR / "ui" / "menu_btn_exit_normal.png"
    UI_BTN_EXIT_HOV = ASSETS_DIR / "ui" / "menu_btn_exit_hover.png"
