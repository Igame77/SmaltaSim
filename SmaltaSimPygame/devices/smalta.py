from enum import Enum
from typing import List
from devices.device_base import DeviceBase
from core.dependency_action import DependencyAction, DependencyType
from core.algorithm_service import Algorithm, Action, ActionName
from controls.thumbler import Thumbler
from controls.big_button import BigButton
from controls.lamp import Lamp
from controls.lightbox import Lightbox
from controls.gauge_arrow import GaugeArrow
from controls.knobs import RotateStepWheel, PotWheel
from config import Assets

class SmaltaPage(Enum):
    LO01P = "ЛО01-П"
    LO01R = "ЛО01-Р"
    LO01I_LO01K = "ЛО01-И + ЛО01-К"

def create_smalta_device() -> DeviceBase:
    pages = [SmaltaPage.LO01P, SmaltaPage.LO01R, SmaltaPage.LO01I_LO01K]
    device = DeviceBase("LO01_Smalta", "ЛО01 Смальта", pages, SmaltaPage.LO01P)

    device.set_background(SmaltaPage.LO01P, Assets.SMALTA_LO01P)
    device.set_background(SmaltaPage.LO01R, Assets.SMALTA_LO01R)
    device.set_background(SmaltaPage.LO01I_LO01K, Assets.SMALTA_LO01I_LO01K)

    # ---------------- PAGE LO01P ----------------
    # Thumblers in center (horizontal, startup_rotation=90)
    device.add_element(Thumbler("lo01p_thumbler_1channel", 320, 485, SmaltaPage.LO01P, startup_rotation=90))
    device.add_element(Thumbler("lo01p_thumbler_2channel", 361, 485, SmaltaPage.LO01P, startup_rotation=90))
    device.add_element(Thumbler("lo01p_thumbler_3channel", 401, 485, SmaltaPage.LO01P, startup_rotation=90))
    device.add_element(Thumbler("lo01p_thumbler_4channel", 442, 485, SmaltaPage.LO01P, startup_rotation=90))

    # Lightboxes (Receivers)
    device.add_element(Lightbox("lo01p_reciever_1channel", 323, 594, SmaltaPage.LO01P, "ПРИЕМНИК\nI КАНАЛ"))
    device.add_element(Lightbox("lo01p_reciever_2channel", 364, 594, SmaltaPage.LO01P, "ПРИЕМНИК\nII КАНАЛ"))
    device.add_element(Lightbox("lo01p_reciever_3channel", 404, 594, SmaltaPage.LO01P, "ПРИЕМНИК\nIII КАНАЛ"))
    device.add_element(Lightbox("lo01p_reciever_4channel", 444, 594, SmaltaPage.LO01P, "ПРИЕМНИК\nIV КАНАЛ"))
    device.add_element(Lightbox("lo01p_antenna_leftside", 486, 594, SmaltaPage.LO01P, "АНТЕННА\nЛЕВЫЙ БОРТ"))

    # Lightboxes (Transmitters)
    device.add_element(Lightbox("lo01p_transmitter_1channel", 323, 676, SmaltaPage.LO01P, "ПЕРЕДАТЧИК\nI КАНАЛ"))
    device.add_element(Lightbox("lo01p_transmitter_2channel", 364, 676, SmaltaPage.LO01P, "ПЕРЕДАТЧИК\nII КАНАЛ"))
    device.add_element(Lightbox("lo01p_transmitter_3channel", 404, 676, SmaltaPage.LO01P, "ПЕРЕДАТЧИК\nIII КАНАЛ"))
    device.add_element(Lightbox("lo01p_transmitter_4channel", 444, 676, SmaltaPage.LO01P, "ПЕРЕДАТЧИК\nIV КАНАЛ"))
    device.add_element(Lightbox("lo01p_antenna_rightside", 486, 676, SmaltaPage.LO01P, "АНТЕННА\nПРАВЫЙ БОРТ"))

    # Lightboxes (Defects - Orange)
    defect_color = (255, 140, 0)
    device.add_element(Lightbox("lo01p_defect_1channel", 323, 757, SmaltaPage.LO01P, "НЕИСПРАВНОСТЬ\nI КАНАЛ", bg_color=defect_color))
    device.add_element(Lightbox("lo01p_defect_2channel", 364, 757, SmaltaPage.LO01P, "НЕИСПРАВНОСТЬ\nII КАНАЛ", bg_color=defect_color))
    device.add_element(Lightbox("lo01p_defect_3channel", 404, 757, SmaltaPage.LO01P, "НЕИСПРАВНОСТЬ\nIII КАНАЛ", bg_color=defect_color))
    device.add_element(Lightbox("lo01p_defect_4channel", 444, 757, SmaltaPage.LO01P, "НЕИСПРАВНОСТЬ\nIV КАНАЛ", bg_color=defect_color))
    device.add_element(Lightbox("lo01p_1cooler", 486, 757, SmaltaPage.LO01P, "ВЕНТИЛЯТОР I"))

    # Lightboxes (Status)
    device.add_element(Lightbox("lo01p_glow_on", 323, 836, SmaltaPage.LO01P, "НАКАЛ\nВКЛЮЧЕН"))
    device.add_element(Lightbox("lo01p_simulator", 364, 836, SmaltaPage.LO01P, "ИМИТАТОР"))
    device.add_element(Lightbox("lo01p_modulation", 444, 836, SmaltaPage.LO01P, "МОДУЛЯЦИЯ"))
    device.add_element(Lightbox("lo01p_2cooler", 486, 836, SmaltaPage.LO01P, "ВЕНТИЛЯТОР II"))

    # Thumblers at bottom
    device.add_element(Thumbler(
        "lo01p_thumbler_simulator", 590, 457, SmaltaPage.LO01P,
        dependency_actions=[DependencyAction(DependencyType.REPLACE, "lo01p_simulator", {0: 0, 1: 1})]
    ))
    device.add_element(Thumbler("lo01p_thumbler_antenna_leftside", 588, 711, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_antenna_rightside", 587, 794, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_light", 657, 794, SmaltaPage.LO01P))

    # BigButtons at bottom
    btn_glow_on_deps = [
        DependencyAction(DependencyType.REPLACE, "lo01p_glow_on", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01r_lamp_heating", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01r_lamp_heating", {1: 0}, delayed_time_seconds=5),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_1channel", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_2channel", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_3channel", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_4channel", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_1channel_arrow", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_2channel_arrow", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_3channel_arrow", {1: 1}, delayed_time_seconds=10),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_4channel_arrow", {1: 1}, delayed_time_seconds=10),
    ]
    device.add_element(BigButton(
        "lo01p_button_reciever_glow_on", 580, 530, SmaltaPage.LO01P,
        dependency_actions=btn_glow_on_deps,
        dependency_secure_element_name="lo01p_button_reciever_glow_off"
    ))

    btn_glow_off_deps = [
        DependencyAction(DependencyType.REPLACE, "lo01p_glow_on", {1: 0}, delayed_time_seconds=8),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_1channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_2channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_3channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_4channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_1channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_2channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_3channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_reciever_4channel", {1: 0}),
    ]
    device.add_element(BigButton(
        "lo01p_button_reciever_glow_off", 650, 528, SmaltaPage.LO01P,
        dependency_actions=btn_glow_off_deps,
        dependency_secure_element_name="lo01p_button_reciever_glow_on"
    ))

    btn_tx_on_deps = [
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_1channel", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_2channel", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_3channel", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_4channel", {1: 1}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_1channel_arrow", {1: 5}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_2channel_arrow", {1: 5}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_3channel_arrow", {1: 5}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_4channel_arrow", {1: 5}),
    ]
    device.add_element(BigButton(
        "lo01p_button_transmitter_on", 580, 612, SmaltaPage.LO01P,
        dependency_actions=btn_tx_on_deps,
        dependency_secure_element_name="lo01p_button_transmitter_off"
    ))

    btn_tx_off_deps = [
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_1channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_2channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_3channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_4channel", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_1channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_2channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_3channel_arrow", {1: 0}),
        DependencyAction(DependencyType.REPLACE, "lo01p_transmitter_4channel_arrow", {1: 0}),
    ]
    device.add_element(BigButton(
        "lo01p_button_transmitter_off", 650, 612, SmaltaPage.LO01P,
        dependency_actions=btn_tx_off_deps,
        dependency_secure_element_name="lo01p_button_transmitter_on"
    ))

    device.add_element(BigButton("lo01p_button_control", 650, 447, SmaltaPage.LO01P))
    device.add_element(BigButton("lo01p_button_eject", 650, 694, SmaltaPage.LO01P))

    # Top right thumblers
    device.add_element(Thumbler("lo01p_thumbler_power", 108, 1146, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_cold", 108, 1164, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_autosarpp", 108, 1208, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_aircontrol", 108, 1229, SmaltaPage.LO01P))

    # Bottom right thumblers
    device.add_element(Thumbler("lo01p_thumbler_cooler", 648, 1146, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_light_maintance", 648, 1164, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_light_advanced", 648, 1208, SmaltaPage.LO01P))
    device.add_element(Thumbler("lo01p_thumbler_light_table", 648, 1229, SmaltaPage.LO01P))

    # Gauge arrows (Left - Receiver current)
    device.add_element(GaugeArrow("lo01p_reciever_1channel_arrow", 168, 231, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_reciever_2channel_arrow", 343, 235, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_reciever_3channel_arrow", 519, 231, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_reciever_4channel_arrow", 689, 235, SmaltaPage.LO01P, startup_rotation=35))

    # Gauge arrows (Right - Transmitter current)
    device.add_element(GaugeArrow("lo01p_transmitter_1channel_arrow", 170, 976, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_transmitter_2channel_arrow", 346, 978, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_transmitter_3channel_arrow", 521, 981, SmaltaPage.LO01P, startup_rotation=35))
    device.add_element(GaugeArrow("lo01p_transmitter_4channel_arrow", 689, 976, SmaltaPage.LO01P, startup_rotation=35))

    # ---------------- PAGE LO01R ----------------
    device.add_element(Thumbler("lo01r_reciever_1channel", 451, 121, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_reciever_2channel", 450, 192, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_reciever_3channel", 450, 265, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_reciever_4channel", 449, 329, SmaltaPage.LO01R))

    device.add_element(Thumbler("lo01r_transmitter_1channel", 451, 398, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_transmitter_2channel", 453, 465, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_transmitter_3channel", 452, 529, SmaltaPage.LO01R))
    device.add_element(Thumbler("lo01r_transmitter_4channel", 453, 601, SmaltaPage.LO01R))

    device.add_element(Lamp("lo01r_lamp_network_27v", 181, 853, SmaltaPage.LO01R))
    device.add_element(Lamp("lo01r_lamp_equal", 319, 807, SmaltaPage.LO01R))
    device.add_element(Lamp("lo01r_lamp_+10v", 325, 894, SmaltaPage.LO01R))
    device.add_element(Lamp("lo01r_lamp_heating", 605, 851, SmaltaPage.LO01R))

    device.add_element(Thumbler("lo01r_antenna_equal", 378, 813, SmaltaPage.LO01R))
    device.add_element(RotateStepWheel("lo01r_modulation", 494, 822, SmaltaPage.LO01R, startup_rotation=30, rotation_step_degrees=30, max_value=5))

    # ---------------- PAGE LO01I_LO01K ----------------
    device.add_element(Thumbler("lo01i_thumbler_1generator", 319, 343, SmaltaPage.LO01I_LO01K))

    def make_gen_deps():
        return [
            DependencyAction(DependencyType.ADD, "lo01p_reciever_1channel_arrow", {0: -5, 1: 5}),
            DependencyAction(DependencyType.ADD, "lo01p_reciever_2channel_arrow", {0: -5, 1: 5}),
            DependencyAction(DependencyType.ADD, "lo01p_reciever_3channel_arrow", {0: -5, 1: 5}),
            DependencyAction(DependencyType.ADD, "lo01p_reciever_4channel_arrow", {0: -5, 1: 5}),
            DependencyAction(DependencyType.ADD, "lo01p_transmitter_1channel_arrow", {0: 2, 1: -2}),
            DependencyAction(DependencyType.ADD, "lo01p_transmitter_2channel_arrow", {0: 2, 1: -2}),
            DependencyAction(DependencyType.ADD, "lo01p_transmitter_3channel_arrow", {0: 2, 1: -2}),
            DependencyAction(DependencyType.ADD, "lo01p_transmitter_4channel_arrow", {0: 2, 1: -2}),
        ]

    device.add_element(Thumbler("lo01i_thumbler_2generator", 319, 465, SmaltaPage.LO01I_LO01K, dependency_actions=make_gen_deps()))
    device.add_element(Thumbler("lo01i_thumbler_3generator", 444, 346, SmaltaPage.LO01I_LO01K, dependency_actions=make_gen_deps()))
    device.add_element(Thumbler("lo01i_thumbler_4generator", 444, 465, SmaltaPage.LO01I_LO01K, dependency_actions=make_gen_deps()))

    device.add_element(Thumbler("lo01k_modulation_13channel", 280, 1160, SmaltaPage.LO01I_LO01K))
    device.add_element(Thumbler("lo01k_modulation_24channel", 280, 1265, SmaltaPage.LO01I_LO01K))

    device.add_element(PotWheel("lo01p_brightness", 0, 0, SmaltaPage.LO01P))

    # Calibrate replacement skins against the assembled panel, not legacy hit boxes.
    from devices.panel_calibration import calibrate_smalta
    calibrate_smalta(device)

    return device


def get_smalta_algorithms() -> List[Algorithm]:
    # 1. Подготовка к включению
    prep_start = {
        "lo01p_thumbler_simulator": 1,
        "lo01p_simulator": 1,
        "lo01r_modulation": 4
    }
    prep_end = {
        "lo01p_thumbler_light": 1,
        "lo01p_thumbler_1channel": 1,
        "lo01p_thumbler_2channel": 1,
        "lo01p_thumbler_3channel": 1,
        "lo01p_thumbler_4channel": 1,
        "lo01p_thumbler_simulator": 0,
        "lo01r_reciever_1channel": 1,
        "lo01r_reciever_2channel": 1,
        "lo01r_reciever_3channel": 1,
        "lo01r_reciever_4channel": 1,
        "lo01r_transmitter_1channel": 1,
        "lo01r_transmitter_2channel": 1,
        "lo01r_transmitter_3channel": 1,
        "lo01r_transmitter_4channel": 1,
        "lo01r_antenna_equal": 1,
        "lo01r_modulation": 0,
        "lo01k_modulation_13channel": 1,
        "lo01k_modulation_24channel": 1
    }
    prep_actions = [
        Action(
            ActionName.CLICK, "lo01p_thumbler_light",
            hint_text="Установите данный тумблер в положение ПОДСВЕТ",
            expected_value=1,
            hint_indirect="Обеспечьте визуальный контроль: включите подсветку приборов изделия",
            hint_clarify="Блок ЛО01П: найдите группу тумблеров каналов и включите тумблер 'ПОДСВЕТ'"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_1channel",
            hint_text="Установите данный тумблер в положение I КАНАЛ",
            expected_value=1,
            hint_indirect="Подготовьте первый приёмо-передающий канал на пульте управления",
            hint_clarify="Блок ЛО01П: переведите тумблер питания I канала в положение 'I КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_2channel",
            hint_text="Установите данный тумблер в положение II КАНАЛ",
            expected_value=1,
            hint_indirect="Подготовьте второй канал на пульте управления",
            hint_clarify="Блок ЛО01П: переведите тумблер питания II канала в положение 'II КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_3channel",
            hint_text="Установите данный тумблер в положение III КАНАЛ",
            expected_value=1,
            hint_indirect="Подготовьте третий канал на пульте управления",
            hint_clarify="Блок ЛО01П: переведите тумблер питания III канала в положение 'III КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_4channel",
            hint_text="Установите данный тумблер в положение IV КАНАЛ",
            expected_value=1,
            hint_indirect="Подготовьте четвёртый канал на пульте управления",
            hint_clarify="Блок ЛО01П: переведите тумблер питания IV канала в положение 'IV КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_simulator",
            hint_text="Установите данный тумблер в положение ОТКЛ.",
            expected_value=0,
            hint_indirect="Для штатной подготовки отключите режим имитации сигналов",
            hint_clarify="Блок ЛО01П: проверьте тумблер 'ИМИТАТОР' и установите его в положение 'ОТКЛ.'"
        ),
        Action(
            ActionName.CLICK, "lo01r_reciever_1channel",
            hint_text="Установите данный тумблер в положение I КАНАЛ",
            expected_value=1,
            hint_indirect="На распределительном блоке подключите приёмный тракт первого канала",
            hint_clarify="Блок ЛО01Р: найдите секцию 'ПРИЕМ' и включите тумблер I канала"
        ),
        Action(
            ActionName.CLICK, "lo01r_reciever_2channel",
            hint_text="Установите данный тумблер в положение II КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите приёмный тракт второго канала",
            hint_clarify="Блок ЛО01Р: секция 'ПРИЕМ' -> переведите тумблер II канала в положение 'II КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_reciever_3channel",
            hint_text="Установите данный тумблер в положение III КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите приёмный тракт третьего канала",
            hint_clarify="Блок ЛО01Р: секция 'ПРИЕМ' -> переведите тумблер III канала в положение 'III КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_reciever_4channel",
            hint_text="Установите данный тумблер в положение IV КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите приёмный тракт четвёртого канала",
            hint_clarify="Блок ЛО01Р: секция 'ПРИЕМ' -> переведите тумблер IV канала в положение 'IV КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_transmitter_1channel",
            hint_text="Установите данный тумблер в положение I КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите передающий тракт первого канала",
            hint_clarify="Блок ЛО01Р: найдите секцию 'ПЕРЕДАЧА' и включите тумблер I канала"
        ),
        Action(
            ActionName.CLICK, "lo01r_transmitter_2channel",
            hint_text="Установите данный тумблер в положение II КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите передающий тракт второго канала",
            hint_clarify="Блок ЛО01Р: секция 'ПЕРЕДАЧА' -> переведите тумблер II канала в положение 'II КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_transmitter_3channel",
            hint_text="Установите данный тумблер в положение III КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите передающий тракт третьего канала",
            hint_clarify="Блок ЛО01Р: секция 'ПЕРЕДАЧА' -> переведите тумблер III канала в положение 'III КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_transmitter_4channel",
            hint_text="Установите данный тумблер в положение IV КАНАЛ",
            expected_value=1,
            hint_indirect="Подключите передающий тракт четвёртого канала",
            hint_clarify="Блок ЛО01Р: секция 'ПЕРЕДАЧА' -> переведите тумблер IV канала в положение 'IV КАНАЛ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_antenna_equal",
            hint_text="Установите данный тумблер в положение Эквивалент",
            expected_value=1,
            hint_indirect="Обеспечьте безопасность излучения: нагрузите станцию на эквивалент антенны",
            hint_clarify="Блок ЛО01Р: переведите тумблер антенны в положение 'ЭКВИВАЛЕНТ'"
        ),
        Action(
            ActionName.CLICK, "lo01r_modulation",
            hint_text="Установите данный переключатель в положение ОТКЛ. (0)",
            expected_value=0,
            hint_indirect="Отключите внутреннюю модуляцию для исходной калибровки аппаратуры",
            hint_clarify="Блок ЛО01Р: переключатель 'МОДУЛЯЦИЯ' установите в положение 0 (ОТКЛ.)"
        ),
        Action(
            ActionName.CLICK, "lo01k_modulation_13channel",
            hint_text="Установите данный тумблер в положение ВКЛ.",
            expected_value=1,
            hint_indirect="Подготовьте модуляционные цепи для нечётных каналов (1 и 3)",
            hint_clarify="Блок ЛО01К: включите тумблер модуляции каналов 1-3 в положение 'ВКЛ.'"
        ),
        Action(
            ActionName.CLICK, "lo01k_modulation_24channel",
            hint_text="Установите данный тумблер в положение ВКЛ.",
            expected_value=1,
            hint_indirect="Подготовьте модуляционные цепи для чётных каналов (2 и 4)",
            hint_clarify="Блок ЛО01К: включите тумблер модуляции каналов 2-4 в положение 'ВКЛ.'"
        ),
    ]
    algo_prep = Algorithm("Подготовка изделия ЛО01 к включению", prep_start, prep_end, prep_actions)

    # 2. Включение изделия ЛО01
    launch_start = {
        "lo01p_1cooler": 1,
        "lo01p_2cooler": 1,
        "lo01r_lamp_network_27v": 1,
        "lo01r_lamp_equal": 1,
        "lo01r_lamp_+10v": 1,
        "lo01p_thumbler_light": 1,
        "lo01p_thumbler_1channel": 1,
        "lo01p_thumbler_2channel": 1,
        "lo01p_thumbler_3channel": 1,
        "lo01p_thumbler_4channel": 1,
        "lo01p_thumbler_simulator": 0,
        "lo01r_reciever_1channel": 1,
        "lo01r_reciever_2channel": 1,
        "lo01r_reciever_3channel": 1,
        "lo01r_reciever_4channel": 1,
        "lo01r_transmitter_1channel": 1,
        "lo01r_transmitter_2channel": 1,
        "lo01r_transmitter_3channel": 1,
        "lo01r_transmitter_4channel": 1,
        "lo01r_antenna_equal": 1,
        "lo01r_modulation": 0,
        "lo01k_modulation_13channel": 1,
        "lo01k_modulation_24channel": 1,
    }
    launch_actions = [
        Action(
            ActionName.CLICK, "lo01p_button_reciever_glow_on",
            hint_text="Включите ПРОГРЕВ",
            expected_value=1,
            hint_indirect="Запустите систему: подайте накал и начните прогрев радиоаппаратуры станции",
            hint_clarify="Блок ЛО01П: в секции 'ПРИЕМ' нажмите кнопку включения прогрева/накала"
        ),
        Action(
            ActionName.IDLE, "lo01r_lamp_heating",
            hint_text="Дождитесь окончания прогрева (лампа погаснет)",
            expected_value=0,
            use_in_examine_check=True,
            hint_indirect="Ожидайте стабилизации теплового режима радиоламп станции",
            hint_clarify="Блок ЛО01Р: контролируйте сигнальную лампу 'ПРОГРЕВ' до её погасания"
        ),
        Action(
            ActionName.IDLE, "lo01p_reciever_1channel",
            hint_text="Дождитесь включения высокого напряжения (загорятся табло)",
            expected_value=1,
            hint_indirect="Ожидайте автоматической подачи анодного высокого напряжения",
            hint_clarify="Блок ЛО01П: контролируйте загорание световых табло каналов приёма"
        ),
        Action(
            ActionName.INFO, "lo01p_reciever_1channel_arrow",
            hint_text="Заметьте: стрелки приборов 'ПРИЕМ' показывают значение менее 20 мкА",
            hint_indirect="Оцените исходную работоспособность приёмного тракта по приборам",
            hint_clarify="Блок ЛО01П: проверьте стрелочные миллиамперметры каналов 'ПРИЕМ' (норма < 20 мкА)"
        ),
        Action(
            ActionName.CLICK, "lo01p_button_transmitter_on",
            hint_text="Теперь включите передатчик",
            expected_value=1,
            hint_indirect="Переведите комплекс в режим излучения: активируйте передающий тракт",
            hint_clarify="Блок ЛО01П: в секции 'ПЕРЕДАЧА' нажмите кнопку включения передатчика"
        ),
        Action(
            ActionName.INFO, "lo01p_transmitter_1channel_arrow",
            hint_text="Заметьте: стрелки приборов 'ПЕРЕДАЧА' показывают более 10 мкА",
            hint_indirect="Проконтролируйте выходную мощность и рабочие токи передатчика",
            hint_clarify="Блок ЛО01П: проверьте стрелочные индикаторы 'ПЕРЕДАЧА' (норма > 10 мкА)"
        ),
        Action(
            ActionName.CLICK, "lo01p_thumbler_simulator",
            hint_text="Включите имитатор",
            expected_value=1,
            hint_indirect="Проверьте отклик аппаратуры: задействуйте встроенный имитатор сигналов",
            hint_clarify="Блок ЛО01П: включите тумблер 'ИМИТАТОР' в верхнее положение"
        ),
        Action(
            ActionName.CLICK, "lo01i_thumbler_2generator",
            hint_text="Включите генератор 2",
            expected_value=1,
            hint_indirect="Подайте высокочастотный помеховый сигнал со второго генератора",
            hint_clarify="Блок ЛО01И: найдите секцию генераторов и включите тумблер 'ГЕНЕРАТОР 2'"
        ),
        Action(
            ActionName.INFO, "lo01p_reciever_1channel_arrow",
            hint_text="Заметьте: стрелки приборов 'ПРИЕМ' показывают завышенные значения",
            hint_indirect="Оцените реакцию приёмного тракта на тестовый помеховый сигнал",
            hint_clarify="Блок ЛО01П: обратите внимание на возросшие показания стрелок приборов 'ПРИЕМ'"
        ),
        Action(
            ActionName.INFO, "lo01p_transmitter_1channel_arrow",
            hint_text="А стрелки 'ПЕРЕДАЧА' отклонились от первоначального значения",
            hint_indirect="Оцените реакцию передатчика на сигнал активной помехи",
            hint_clarify="Блок ЛО01П: заметьте отклонение стрелок индикаторов 'ПЕРЕДАЧА' от начального уровня"
        ),
    ]
    algo_launch = Algorithm("Включение изделия ЛО01", launch_start, {}, launch_actions)

    # 3. Выключение изделия ЛО01
    stop_start = dict(launch_start)
    stop_start.update({
        "lo01p_button_reciever_glow_on": 1,
        "lo01p_glow_on": 1,
        "lo01r_lamp_heating": 0,
        "lo01p_reciever_1channel": 1,
        "lo01p_reciever_2channel": 1,
        "lo01p_reciever_3channel": 1,
        "lo01p_reciever_4channel": 1,
        "lo01p_transmitter_1channel": 1,
        "lo01p_transmitter_2channel": 1,
        "lo01p_transmitter_3channel": 1,
        "lo01p_transmitter_4channel": 1,
        "lo01p_reciever_1channel_arrow": 6,
        "lo01p_reciever_2channel_arrow": 6,
        "lo01p_reciever_3channel_arrow": 6,
        "lo01p_reciever_4channel_arrow": 6,
        "lo01p_button_transmitter_on": 1,
        "lo01p_transmitter_1channel_arrow": 3,
        "lo01p_transmitter_2channel_arrow": 3,
        "lo01p_transmitter_3channel_arrow": 3,
        "lo01p_transmitter_4channel_arrow": 3,
        "lo01p_thumbler_simulator": 1,
        "lo01p_simulator": 1,
        "lo01i_thumbler_2generator": 1,
    })
    stop_actions = [
        Action(
            ActionName.CLICK, "lo01p_thumbler_simulator",
            hint_text="Отключите имитатор",
            expected_value=0,
            hint_indirect="Начните выключение станции: снимите тестовые воздействия имитатора",
            hint_clarify="Блок ЛО01П: отключите тумблер 'ИМИТАТОР' (переведите в положение ОТКЛ.)"
        ),
        Action(
            ActionName.CLICK, "lo01p_button_transmitter_off",
            hint_text="Отключите передатчик",
            expected_value=1,
            hint_indirect="Прекратите излучение: обесточьте передающий комплекс станции",
            hint_clarify="Блок ЛО01П: в секции 'ПЕРЕДАЧА' нажмите кнопку выключения передатчика"
        ),
        Action(
            ActionName.CLICK, "lo01p_button_reciever_glow_off",
            hint_text="Отключите приемник",
            expected_value=1,
            hint_indirect="Обесточьте приёмные тракты и отключите цепи накала ламп",
            hint_clarify="Блок ЛО01П: в секции 'ПРИЕМ' нажмите кнопку отключения накала ('ОТКЛ. НАКАЛ')"
        ),
        Action(
            ActionName.IDLE, "lo01p_glow_on",
            hint_text="Дождитесь выключения накала",
            expected_value=0,
            use_in_examine_check=True,
            hint_indirect="Ожидайте полного снятия накальных напряжений и остывания ламп",
            hint_clarify="Блок ЛО01П: проконтролируйте погасание сигнального табло накала 'НАКАЛ ВКЛ.'"
        ),
        Action(
            ActionName.CLICK, "lo01i_thumbler_2generator",
            hint_text="Выключите генератор 2",
            expected_value=0,
            hint_indirect="Завершите отключение комплекса: обесточьте вспомогательный генератор помех",
            hint_clarify="Блок ЛО01И: переведите тумблер 'ГЕНЕРАТОР 2' в положение ВЫКЛ."
        ),
    ]
    algo_stop = Algorithm("Выключение изделия ЛО01", stop_start, {}, stop_actions)

    return [algo_prep, algo_launch, algo_stop]
