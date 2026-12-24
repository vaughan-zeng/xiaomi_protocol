"""Constants and device entity descriptions for the Xiaomi Protocol integration.

Note:
- MIoT models use `name` as the polling status dictionary key.
- miio models use `key` as the polling status key.
- Ensure each entity's `name` (MIoT) or `key` (miio) is unique per device model.
"""

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Callable, Any, Dict, Optional, Union, List

from homeassistant.helpers.entity import EntityDescription
from homeassistant.components.switch import SwitchDeviceClass, SwitchEntityDescription
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass, SensorEntityDescription
from homeassistant.components.number import NumberDeviceClass, NumberEntityDescription
from homeassistant.components.select import SelectEntityDescription
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntityDescription
from homeassistant.components.text import TextMode, TextEntityDescription
from homeassistant.components.light import LightEntityDescription, ColorMode
from homeassistant.components.cover import CoverDeviceClass, CoverEntityDescription
from homeassistant.components.fan import FanEntityDescription, FanEntityFeature
from homeassistant.components.button import ButtonEntityDescription
from homeassistant.components.alarm_control_panel import AlarmControlPanelEntityDescription, AlarmControlPanelEntityFeature
from homeassistant.components.media_player import MediaPlayerEntityDescription, MediaPlayerEntityFeature, MediaType
from homeassistant.components.climate import ClimateEntityDescription, ClimateEntityFeature
from homeassistant.components.climate.const import HVACMode
from homeassistant.const import (
    EntityCategory,
    Platform,
    PERCENTAGE,
    UnitOfEnergy,
    UnitOfElectricPotential,
    UnitOfElectricCurrent,
    UnitOfTime,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfVolume,
    DEGREE,
    LIGHT_LUX,
    ATTR_DEFAULT_NAME,
)


DOMAIN = "xiaomi_protocol"
NO_SETUP_ENTRY = "no_setup_entry"

# Config flow
CONF_FLOW_TYPE = "config_flow_device"
CONF_USE_DEFAULT_NAME_FLAG = "use_default_name_flag"
CONF_TEMP_SENSOR = "temp_sensor"
CONF_HUMIDITY_SENSOR = "humidity_sensor"
CONF_HEATING_MODE = "heating_mode"

# Keys
KEY_COORDINATOR = "coordinator"
KEY_DEVICE = "device"

# Attributes
ATTR_AVAILABLE = "available"
# ATTR_MAC = "mac_address"
ATTR_AC_MODEL = "ac_model"
ATTR_CURRENT_HUMIDITY_ENTITY = "current_humidity_entity"
ATTR_CURRENT_TEMPERATURE_ENTITY = "current_temperature_entity"
ATTR_TEMPERATURE_UNIT = "temperature_unit"
ATTR_SWING_ANGLE = "swing_angle"
ATTR_LCD_LEVEL = "lcd_level"
ATTR_VOLUME_STATE = "volume_state"

# Properties
PROTOCOL = "protocol"
# COORDINATOR = "coordinator"
MAX_PROPERTIES = "max_properties"
CAN_USE_STATUS = "can_use_status"
USE_DEFAULT_NAME = "use_default_name"
# SINGLE_PROPERTY_REQUEST = "single_property_request"

YEELIGHT_DEFAULT_MAX_KELVIN = 6500
YEELIGHT_DEFAULT_MIN_KELVIN = 2700

# Status
# [{'did': '', 'siid': 2, 'piid': 1, 'code': 0}]
SUCCESS = ["ok"]
MIOT_SET_SUCCESS = 0



class FanMode(str, Enum):
# Possible fan state
    FAN_ON = "on"
    FAN_OFF = "off"
    FAN_AUTO = "auto"
    FAN_LOW = "low"
    FAN_MEDIUM = "medium"
    FAN_HIGH = "high"
    FAN_TOP = "top"
    FAN_MIDDLE = "middle"
    FAN_FOCUS = "focus"
    FAN_DIFFUSE = "diffuse"

    FAN_SILENT = "silent"
    FAN_STANDARD = "standard"
    FAN_TURBO = "turbo"
    FAN_FIERCE = "fierce"

    FAN_SPEED1 = "speed1"
    FAN_SPEED2 = "speed2"
    FAN_SPEED3 = "speed3"
    FAN_SPEED4 = "speed4"
    FAN_SPEED5 = "speed5"


class YeelinkFanSpeedCode(int, Enum):
    FAN_LOW = 0
    FAN_MEDIUM = 1
    FAN_HIGH = 2
    FAN_FIERCE = 9


class PresetMode(str, Enum):
# Possible preset state
    PRESET_NONE = "None"
    PRESET_ECO = "energy-saving"
    PRESET_AWAY = "away"
    PRESET_BOOST = "boost"
    PRESET_COMFORT = "comfort"
    PRESET_HOME = "home"
    PRESET_SLEEP = "sleep"
    PRESET_ACTIVITY = "activity"
    PRESET_REST = "rest"  # sleep + comfort
    PRESET_STRAIGHT = "Straight "        # Direct airflow (fixed speed)
    PRESET_NATURAL = "Natural" 


class DmakerFanPresetModeCode(int, Enum):
    PRESET_STRAIGHT = 0
    PRESET_NATURAL = 1


class SwingMode(str, Enum):
# Possible swing state
    SWING_ON = "on"
    SWING_OFF = "off"
    SWING_BOTH = "both"
    SWING_VERTICAL = "vertical"
    SWING_HORIZONTAL = "horizontal"

    SWING_FIXED = "fixed"
    SWING_AUTO = "auto"


# class HVACMode(str, Enum):
#     COOL = "cool"
#     HEAT = "heat"
#     OFF = "off"
#     AUTO = "auto"
#     DRY = "dry"
#     FAN_ONLY = "fan_only"


class ACPartner2HAClimate(Enum):
    Heat = HVACMode.HEAT
    Cool = HVACMode.COOL
    Auto = HVACMode.AUTO
    Dehumidify = HVACMode.DRY
    Ventilate = HVACMode.FAN_ONLY
    Off = HVACMode.OFF


class ZhimiACMode2HAClimate(Enum):
    cooling = HVACMode.COOL
    heat = HVACMode.HEAT
    off = HVACMode.OFF
    automode = HVACMode.AUTO
    arefaction = HVACMode.DRY
    wind = HVACMode.FAN_ONLY


DEFAULT_ACRONYMS = {
    "LED", "USB", "LAN", "WAN", "API", "HTTP", "HTTPS", "IP", "MAC", "SSID",
    "Wi-Fi", "CPU", "GPU", "TV", "AC", "DC", "RPM", "PM2.5", "CO2", "RGB",
    "IR", "UV", "AUX", "OTA", "NFC", "UPS", "MP3", "SD", "ESP", "BLE", "TDS"
}


# Supported device models
# Smart plugs
MODEL_CHUANGMI_PLUG_M1 = "chuangmi.plug.m1"
MODEL_CHUANGMI_PLUG_V3 = "chuangmi.plug.v3"
MODEL_CUCO_PLUG_CP1 = "cuco.plug.cp1"
MODEL_CUCO_PLUG_CP2 = "cuco.plug.cp2"
# 86 wall outlets
MODEL_CUCO_PLUG_CO3D = "cuco.plug.co3d"
MODEL_IOT_PLUG_JDLS1 = "iot.plug.jdls1"
# Smart power strips
MODEL_CUCO_PLUG_CP5 = "cuco.plug.cp5"
MODEL_CUCO_PLUG_CP5D = "cuco.plug.cp5d"
# FIVE germicidal lamp
MODEL_UVFIVE_S_LAMP_SLMAP2 = "uvfive.s_lamp.slmap2"
# FIVE sterilization rack
MODEL_UVFIVE_STERILISER_TIGER = "uvfive.steriliser.tiger"
# Mi Home smart clothes dryer
MODEL_HYD_AIRER_ZNLYJ1 = "hyd.airer.znlyj1"
# Mi Water Purifier 1A/400G Pro
MODEL_YUNMI_WATERPURI_LX5 = "yunmi.waterpuri.lx5"
# Yeelight Smart Bath Heater Pro
MODEL_YEELINK_BHF_LIGHT_V1 = "yeelink.bhf_light.v1"
# Yeelight Whiteglow Panel Light
MODEL_YEELINK_LIGHT_PANEL1 = "yeelink.light.panel1"
# Mi Smart Dishwasher (4 Dining Sets)
MODEL_VIOMI_DISHWASHER_M02 = "viomi.dishwasher.m02"
# Mi Smart Mini Wave Washing Machine Pro 3 kg
MODEL_MINIJ_WASHER_V20 = "minij.washer.v20"
# Viomi Smart Washer Dryer
MODEL_VIOMI_WASHER_U2 = "viomi.washer.u2"
# Mi Control Hub (Gateway V3)
MODEL_LUMI_GATEWAY_V3 = "lumi.gateway.v3"
# Aqara Air Conditioning Companion V3
MODEL_LUMI_ACPARTNER_V3 = "lumi.acpartner.v3"
# Mi High-speed Smart Blender
MODEL_CHUNMI_JUICER_A1 = "chunmi.juicer.a1"
# Mi Induction Heating Pressure Rice Cooker 1S
MODEL_CHUNMI_COOKER_K1PRO1 = "chunmi.cooker.k1pro1"
# COKIT mosquito repellent vaporizer CO-Q4
MODEL_DAYANG_MOSQ_QQTQ4 = "dayang.mosq.qqtq4"
# Mijia Smart Air Conditioner (Energy Efficiency Level 3)
MODEL_ZHIMI_AIR_CONDITIONER_MA1 = "zhimi.aircondition.ma1"
# Mi Smart Standing Fan 2
MODEL_DMAKER_FAN_P10 = "dmaker.fan.p10"
# Roborock Vacuum Mop
MODEL_ROBOROCK_VACUUM_A23 = "roborock.vacuum.a23"
# Mi Robot Vacuum Gen 1
MODEL_ROCKROBO_VACUUM_V1 = "rockrobo.vacuum.v1"


# Planned / unsupported device models
# Air Conditioner (1.5 HP / New China Energy Label 1)
MODEL_XIAOMI_AIR_CONDITIONER_M9 = "xiaomi.aircondition.m9"
# Mijia Smart Electric Under Blanket
MODEL_XIAOMI_BLANKET_MJ1 = "xiaomi.blanket.mj1"
# Mi Induction Cooker
MODEL_CHUNMI_IHCOOKER_V1 = "chunmi.ihcooker.v1"
# Mi Smart Multi-functional Kettle
MODEL_CHUMI_HEALTH_POT_CMPA1 = "chunmi.health_pot.cmpa1"
# Smartmi DC Pedestal Fan
MODEL_ZHIMI_FAN_V3 = "zhimi.fan.v3"
""


# manufacturer
PREFIX_MANUFACTURER_DICT = {
    "chuangmi": "Chuangmi",
    "chunmi": "Chunmi",
    "cuco": "Gosund",
    "dayang": "DAYANG",
    "dmaker": "Dmaker",
    "hyd": "hyd (Hooeasy)",
    "iot": "Xiaomi-compatible device",
    "lumi": "Lumi",
    "minij": "MINIJ",
    "roborock": "Roborock",
    "uvfive": "uvFive",
    "viomi": "VIOMI",
    "xiaomi": "XIAOMI",
    "yunmi": "VIOMI",
    "yeelink": "Yeelight",
    "zhimi": "Zhimi",
}


# Model properties
MODELS = {
    MODEL_LUMI_GATEWAY_V3: {
        ATTR_DEFAULT_NAME: "Gateway",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
    MODEL_LUMI_ACPARTNER_V3: {
        ATTR_DEFAULT_NAME: "AC Partner",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
    MODEL_CHUANGMI_PLUG_M1: {
        ATTR_DEFAULT_NAME: "Plug M1",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
    MODEL_CHUANGMI_PLUG_V3: {
        ATTR_DEFAULT_NAME: "Plug V3",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },

    MODEL_CUCO_PLUG_CP1: {
        ATTR_DEFAULT_NAME: "Plug CP1",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_CUCO_PLUG_CP2: {
        ATTR_DEFAULT_NAME: "Plug CP2 16A",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_CUCO_PLUG_CO3D: {
        ATTR_DEFAULT_NAME: "Wall Outlet CO3D",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_CUCO_PLUG_CP5D: {
        ATTR_DEFAULT_NAME: "Power Strip CP5D",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_UVFIVE_S_LAMP_SLMAP2: {
        ATTR_DEFAULT_NAME: "UV Lamp",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_UVFIVE_STERILISER_TIGER: {
        ATTR_DEFAULT_NAME: "Sterilizer Rack",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_HYD_AIRER_ZNLYJ1: {
        ATTR_DEFAULT_NAME: "HYD Airer",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_YUNMI_WATERPURI_LX5: {
        ATTR_DEFAULT_NAME: "Water Purifier",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_YEELINK_BHF_LIGHT_V1: {
        ATTR_DEFAULT_NAME: "Bath Heater",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_YEELINK_LIGHT_PANEL1: {
        ATTR_DEFAULT_NAME: "Panel Light",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_VIOMI_DISHWASHER_M02: {
        ATTR_DEFAULT_NAME: "Dishwasher",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_MINIJ_WASHER_V20: {
        ATTR_DEFAULT_NAME: "Minij Washer",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_VIOMI_WASHER_U2: {
        ATTR_DEFAULT_NAME: "Viomi Washer",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_IOT_PLUG_JDLS1: {
        ATTR_DEFAULT_NAME: "Wall Outlet M1",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_CHUNMI_JUICER_A1: {
        ATTR_DEFAULT_NAME: "High-speed Smart Blender",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
    MODEL_CHUNMI_COOKER_K1PRO1: {
        ATTR_DEFAULT_NAME: "Rice Cooker",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_DAYANG_MOSQ_QQTQ4: {
        ATTR_DEFAULT_NAME: "Mosquito Repellent Vaporizer",
        PROTOCOL: "miot",
        # COORDINATOR: True,
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_ZHIMI_AIR_CONDITIONER_MA1: {
        ATTR_DEFAULT_NAME: "Air Conditioner MA1",
        PROTOCOL: "miio",
        # COORDINATOR: True,
        MAX_PROPERTIES: 1,
        CAN_USE_STATUS: False,
    },
    MODEL_DMAKER_FAN_P10: {
        ATTR_DEFAULT_NAME: "Dmaker P10 Fan",
        PROTOCOL: "miot",
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: False,
    },
    MODEL_ROBOROCK_VACUUM_A23: {
        ATTR_DEFAULT_NAME: "Roborock Vacuum",
        PROTOCOL: "miio",
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
    MODEL_ROCKROBO_VACUUM_V1: {
        ATTR_DEFAULT_NAME: "Xiaomi Vacuum",
        PROTOCOL: "miio",
        MAX_PROPERTIES: 15,
        CAN_USE_STATUS: True,
    },
}


'''
class EntityDescription(metaclass=FrozenOrThawed, frozen_or_thawed=True):
    """A class that describes Home Assistant entities."""

    # This is the key identifier for this entity
    key: str

    device_class: str | None = None
    entity_category: EntityCategory | None = None
    entity_registry_enabled_default: bool = True
    entity_registry_visible_default: bool = True
    force_update: bool = False
    icon: str | None = None
    has_entity_name: bool = False
    name: str | UndefinedType | None = UNDEFINED
    translation_key: str | None = None
    translation_placeholders: Mapping[str, str] | None = None
    unit_of_measurement: str | None = None


class ToggleEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes toggle entities."""


class SwitchEntityDescription(ToggleEntityDescription, frozen_or_thawed=True):
    """A class that describes switch entities."""

    device_class: SwitchDeviceClass | None = None

    
class SensorEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes sensor entities."""

    device_class: SensorDeviceClass | None = None
    last_reset: datetime | None = None
    native_unit_of_measurement: str | None = None
    options: list[str] | None = None
    state_class: SensorStateClass | str | None = None
    suggested_display_precision: int | None = None
    suggested_unit_of_measurement: str | None = None
    unit_of_measurement: None = None  # Type override, use native_unit_of_measurement

    
class NumberEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes number entities."""

    device_class: NumberDeviceClass | None = None
    max_value: None = None
    min_value: None = None
    mode: NumberMode | None = None
    native_max_value: float | None = None
    native_min_value: float | None = None
    native_step: float | None = None
    native_unit_of_measurement: str | None = None
    step: None = None
    unit_of_measurement: None = None  # Type override, use native_unit_of_measurement


class SelectEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes select entities."""

    options: list[str] | None = None

    
class FanEntityDescription(ToggleEntityDescription, frozen_or_thawed=True):
    """A class that describes fan entities."""


class BinarySensorEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes binary sensor entities."""

    device_class: BinarySensorDeviceClass | None = None


class TextEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes text entities."""

    native_min: int = 0
    native_max: int = MAX_LENGTH_STATE_STATE
    mode: TextMode = TextMode.TEXT
    pattern: str | None = None


class LightEntityDescription(ToggleEntityDescription, frozen_or_thawed=True):
    """A class that describes binary sensor entities."""

    
class CoverEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes cover entities."""

    device_class: CoverDeviceClass | None = None


class ButtonEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes button entities."""

    device_class: ButtonDeviceClass | None = None


class AlarmControlPanelEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes alarm control panel entities."""


class MediaPlayerEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes media player entities."""

    device_class: MediaPlayerDeviceClass | None = None
    volume_step: float | None = None


class ClimateEntityDescription(EntityDescription, frozen_or_thawed=True):
    """A class that describes climate entities."""



'''


@dataclass
class LanMIoTRequiredKeyMixin:
    """A class that describes LAN MIoT entities."""

    is_lanmiot: bool = True

    siid: int | None = None
    piid: int | None = None
    aiid: int | None = None

    available_depend_on_other_key_state: bool = False
    depend_key: str = ""
    depend_key_judge_state: Union[str, List[str]] = ""
    # HA requires 'key' in all EntityDescription subclasses, even if unused
    key: str = "unused"


@dataclass
class LanMIoTSwitchDescription(SwitchEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes switch entities."""

    # key: str = "unused"
    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    turn_on_key: bool = True
    turn_off_key: bool = False


@dataclass
class LanMIoTSensorDescription(SensorEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes sensor entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"
    value_scale: int | None = None
    orig_options: list | None = None
    method: str = ""


@dataclass
class LanMIoTNumberDescription(NumberEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes number entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"


@dataclass
class LanMIoTSelectDescription(SelectEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes select entities."""

    """Select entity options mapping notes:
    - Case 1 (int index): use `options=[...]` ordered by device index (common for MIoT).
    - Case 2 (raw string/non-contiguous values): use `value_mapping={raw_val: display_label}`.
    """
    value_mapping: Optional[Dict[Any, str]] = field(default=None)


@dataclass
class LanMIoTBinarySensorDescription(BinarySensorEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes binary sensor entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"


@dataclass
class LanMIoTTextDescription(TextEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes text entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"


@dataclass
class LanMIoTLightDescription(LightEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes light entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"
    turn_on_key: bool = True
    turn_off_key: bool = False
    supported_features: int = 0
    supported_color_modes: set[ColorMode] = field(default_factory=lambda: {ColorMode.ONOFF})
    default_color_mode: ColorMode = ColorMode.ONOFF  # Explicit default color mode


@dataclass
class LanMIoTCoverDescription(CoverEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes cover entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"


@dataclass
class LanMIoTButtonDescription(ButtonEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes button entities."""

    # available_depend_on_other_key_state: bool = False
    # depend_key: str = ""
    # depend_key_judge_state: str = ""
    # key: str = "unused"
    method: str = ""
    # error_message: str = ""


@dataclass
class LanMIoTFanDescription(FanEntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes fan entities."""

    preset_modes: list | None = None
    supported_features: FanEntityFeature = FanEntityFeature(0)
    turn_on_key: bool = True
    turn_off_key: bool = False


@dataclass
class LanMIoTNoSetupEntryDescription(EntityDescription, LanMIoTRequiredKeyMixin):
    """A class that describes no setup entities."""




FEATURE_CUCO_PLUG_CP1 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Plug",
            siid=2,
            piid=1,
            icon="mdi:power-plug-outline",
            device_class=SwitchDeviceClass.OUTLET,
        ),
    ],
}

FEATURE_CUCO_PLUG_CP2 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Plug",
            siid=2,
            piid=1,
            icon="mdi:power-plug-outline",
            device_class=SwitchDeviceClass.OUTLET,
        ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=3,
            piid=1,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Power Consumption",
            siid=2,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENERGY,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision="",
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Voltage",
            siid=2,
            piid=3,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.VOLTAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
            value_scale=10,
        ),
        LanMIoTSensorDescription(
            name="Current",
            siid=2,
            piid=4,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.CURRENT,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricCurrent.MILLIAMPERE,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=3,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Power",
            siid=3,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.POWER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
            value_scale=10,
        ),
    ],
    # Platform.NUMBER: [
    #     LanMIoTNumberDescription(
    #         name="Countdown time",
    #         siid=2,
    #         piid=5,
    #         # icon="mdi:power-socket-au",
    #         # device_class=,
    #         entity_category=EntityCategory.DIAGNOSTIC,
    #         # entity_registry_enabled_default=False,
    #         native_unit_of_measurement=UnitOfTime.MINUTES,
    #         native_min_value=0,
    #         native_max_value=1440,
    #         native_step=1,
    #     ),
    # ],
}


FEATURE_CUCO_PLUG_CO3D = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Outlet",
            siid=2,
            piid=1,
            icon="mdi:power-socket-uk",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=6,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=7,
            piid=1,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="LED DND mode",
            siid=7,
            piid=3,
            icon="mdi:cog-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Cycle status",
            siid=9,
            piid=1,
            icon="mdi:recycle-variant",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Power consumption",
            siid=8,
            piid=1,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENERGY,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=1,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Current",
            siid=8,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.CURRENT,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=3,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Voltage",
            siid=8,
            piid=3,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.VOLTAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Electric power",
            siid=8,
            piid=4,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.POWER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="DND start time",
            siid=7,
            piid=4,
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=1,
            native_max_value=1440,
            native_step=1,
        ),
        LanMIoTNumberDescription(
            name="DND end time",
            siid=7,
            piid=5,
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=1,
            native_max_value=1440,
            native_step=1,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Off manager",
            siid=7,
            piid=2,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            options=["Line-Off", "Line-On", "Line-Memory"],
        ),
    ],
    Platform.TEXT: [
        LanMIoTTextDescription(
            name="Cycle value",
            siid=9,
            piid=2,
            icon="mdi:recycle-variant",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            mode=TextMode.TEXT,
            # native_min=,
            # native_max=,
            # pattern=,
        ),
    ],
    Platform.BINARY_SENSOR: [
        LanMIoTBinarySensorDescription(
            name="Temperature over",
            siid=10,
            piid=1,
            icon="mdi:thermometer-alert",
            device_class=BinarySensorDeviceClass.PROBLEM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTBinarySensorDescription(
            name="Current over",
            siid=10,
            piid=2,
            icon="mdi:flash-triangle-outline",
            device_class=BinarySensorDeviceClass.PROBLEM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
    ],
}


FEATURE_IOT_PLUG_JDLS1 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Outlet",
            siid=2,
            piid=1,
            icon="mdi:power-socket-uk",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=7,
            piid=7,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=4,
            piid=1,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Power consumption",
            siid=3,
            piid=1,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENERGY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=1,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Current",
            siid=3,
            piid=4,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.CURRENT,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=3,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Voltage",
            siid=3,
            piid=5,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.VOLTAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfElectricPotential.VOLT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
        ),
        LanMIoTSensorDescription(
            name="Electric power",
            siid=3,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.POWER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=1,
            # options="",
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Off manager",
            siid=2,
            piid=2,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            options=["Line-Memory", "Line-Off", "Line-On"],
        ),
    ],
}


FEATURE_CUCO_PLUG_CP5 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Main switch",
            siid=2,
            piid=1,
            # icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet4",
            siid=3,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet3",
            siid=4,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet2",
            siid=5,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet1",
            siid=6,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="USB",
            siid=7,
            piid=1,
            icon="mdi:usb-flash-drive-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=8,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=9,
            piid=2,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Off manager",
            siid=9,
            piid=1,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            options=["Line-On", "Line-Off", "Line-Memory"],
        ),
    ],
}


FEATURE_CUCO_PLUG_CP5D = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Main switch",
            siid=2,
            piid=1,
            # icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet4",
            siid=3,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # available_depend_on_other_key_state = False,
            # depend_key = "Outlet3",
            # depend_key_judge_state= ""
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet3",
            siid=4,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet2",
            siid=5,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Outlet1",
            siid=6,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="USB",
            siid=7,
            piid=1,
            icon="mdi:usb-flash-drive-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=8,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        # LanMIoTSwitchDescription(
        #     name="off-memory",
        #     siid=9,
        #     piid=1,
        #     icon="mdi:cog-outline",
        #     device_class=SwitchDeviceClass.SWITCH,
        #     entity_category=EntityCategory.CONFIG,
        #     entity_registry_enabled_default=False,
        # ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=10,
            piid=1,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="LED DND mode",
            siid=10,
            piid=2,
            icon="mdi:cog-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="DND start Time",
            siid=10,
            piid=3,
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=1,
            native_max_value=1440,
            native_step=1,
        ),
        LanMIoTNumberDescription(
            name="DND end time",
            siid=10,
            piid=4,
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=1,
            native_max_value=1440,
            native_step=1,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Off manager",
            siid=9,
            piid=2,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            options=["Line-On", "Line-Off", "Line-Memory"],
        ),
    ],
}


FEATURE_UVFIVE_S_LAMP_SLMAP2 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Switch",
            siid=2,
            piid=2,
            icon="mdi:lightbulb-cfl",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=4,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Radar",
            siid=5,
            piid=1,
            icon="mdi:radar",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Fault",
            siid=2,
            piid=1,
            icon="mdi:alert-circle",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            options=["NoFault", "CanNotRun",
                     "Invade", "InvadeJam", "TubeBroken"],
        ),
        LanMIoTSensorDescription(
            name="Status",
            siid=2,
            piid=3,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            options=["unknow", "Idle", "Standby", "Running", "Lighted"],
        ),
        LanMIoTSensorDescription(
            name="Left time",
            siid=2,
            piid=7,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.DURATION,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.SECONDS,
            # state_class=,
            # native_precision=,
            # options=[],
        ),
    ],
    # Platform.LIGHT: [
    #     LanMIoTLightDescription(
    #         name="UV lamp",
    #         siid=2,
    #         piid=2,
    #         icon="mdi:lightbulb-cfl",
    #         # device_class=,
    #         # entity_category=EntityCategory.DIAGNOSTIC,
    #         # entity_registry_enabled_default=False,
    #     ),
    # ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="Target time",
            siid=2,
            piid=6,
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=15,
            native_max_value=60,
            native_step=5,
        ),
    ],
}


FEATURE_UVFIVE_STERILISER_TIGER = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Sterilization",
            siid=2,
            piid=3,
            icon="mdi:toaster",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=4,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Alarm",
            siid=3,
            piid=1,
            icon="mdi:alarm-light-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Status",
            siid=2,
            piid=1,
            icon="mdi:progress-clock",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            options=["Running", "Completed", "Cancelled"],
        ),
        LanMIoTSensorDescription(
            name="Process Step",
            siid=2,
            piid=4,
            icon="mdi:cog-transfer-outline",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            options=["Standby", "Fan", "Dry", "DryFan",
                     "Ste", "SteFan", "SteDry", "SteDryFan"],
        ),
        LanMIoTSensorDescription(
            name="Elapsed Time",
            siid=2,
            piid=6,
            icon="mdi:clock-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
        LanMIoTSensorDescription(
            name="Remaining Time",
            siid=2,
            piid=7,
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="Favourite Duration",
            siid=2,
            piid=5,
            icon="mdi:timer-settings-outline",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=15,
            native_max_value=90,
            native_step=5,
            # Only effective when using Favourite sterilize mode
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Sterilize mode",
            siid=2,
            piid=2,
            icon="mdi:chemical-weapon",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["Normal", "Quick", "Favourite"],
        ),
    ],
}


FEATURE_HYD_AIRER_ZNLYJ1 = {
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Fault",
            siid=2,
            piid=1,
            icon="mdi:alert-circle",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            options=["No Faults", "Obstruction", "Overweight", "Overheated"],
        ),
        # LanMIoTSensorDescription(
        #     name="Position",
        #     siid=2,
        #     piid=3,
        #     # icon="mdi:power-socket-au",
        #     device_class=SensorDeviceClass.ENUM,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=,
        #     # state_class=,
        #     # native_precision=,
        #     options=["Middle", "Highest", "Lowest"],
        # ),
        # LanMIoTSensorDescription(
        #     name="Status",
        #     siid=2,
        #     piid=4,
        #     # icon="mdi:power-socket-au",
        #     device_class=SensorDeviceClass.ENUM,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=,
        #     # state_class=,
        #     # native_precision=,
        #     options=["Stopped", "Up", "Down", "Pause"],
        # ),
    ],
    Platform.LIGHT: [
        LanMIoTLightDescription(
            name="Light",
            siid=3,
            piid=1,
            icon="mdi:wall-sconce-flat",
            # supported_features={ColorMode.ONOFF}
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.COVER: [
        LanMIoTCoverDescription(
            name="Airer",
            siid=2,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=CoverDeviceClass.GARAGE,
            # entity_category=,
            # entity_registry_enabled_default=False,
            # motor_down=2,
            # motor_up=1,
            # motor_pause=0,
        ),
    ],
    NO_SETUP_ENTRY: [
        LanMIoTSensorDescription(
            name="Position",
            siid=2,
            piid=3,
            # # icon="mdi:power-socket-au",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=,
            # # state_class=,
            # # native_precision=,
            # options=["Middle", "Highest", "Lowest"],
        ),
        LanMIoTSensorDescription(
            name="Status",
            siid=2,
            piid=4,
            # # icon="mdi:power-socket-au",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=,
            # # state_class=,
            # # native_precision=,
            # options=["Stopped", "Up", "Down", "Pause"],
        ),
    ]
}

'''
Got new status_dict: {
    'Switch status': False, 
    'Power': 0, 
    'Start pause': 1, 
    'Child lock': 0, 
    'Volume': 0, 
    'Customize': 0, 
    'Status': 0, 
    'Device Fault': 0, 
    'Left time': 0, 
    'Total time': 0, 
    'Remain time': 0, 
    'State': 0, 
    'Total process': 0, 
    'Current process': 0, 
    'Fault': 0, 
    'Water consumption': 0, 
    'Power consumption': 0, 
    'Mode': 0, 
    'Start': False, 
    'Pause': 0, 
    'Preset time': 0, 
    'Cycle': 0, 
    'Wash temp': 0, 
    'Rinse times': 0, 
    'Water level': 0, 
    'Dirty detial': 0
}

Got new status_dict: {
    'Switch status': True, 
    'Power': 1, 
    'Start pause': 1, 
    'Child lock': 0, 
    'Volume': 0, 
    'Customize': 0, 
    'Status': 1, 
    'Device Fault': 0, 
    'Left time': 40, 
    'Total time': 40, 
    'Remain time': 40, 
    'State': 1, 
    'Total process': 28, 
    'Current process': 0, 
    'Fault': 0, 
    'Water consumption': 0, 
    'Power consumption': 0, 
    'Mode': 0, 
    'Start': True, 
    'Pause': 1, 
    'Preset time': 0, 
    'Cycle': 0, 
    'Wash temp': 0, 
    'Rinse times': 2, 
    'Water level': 6, 
    'Dirty detial': 0
}
'''

FEATURE_MINIJ_WASHER_V20 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Power",
            siid=5,
            piid=1,
            icon="mdi:power",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            turn_on_key=1,
            turn_off_key=0,
        ),
        # LanMIoTSwitchDescription(
        #     name="Start pause",
        #     siid=5,
        #     piid=2,
        #     icon="mdi:play-pause",
        #     device_class=SwitchDeviceClass.SWITCH,
        #     # entity_category=EntityCategory.CONFIG,
        #     # entity_registry_enabled_default=False,
        # ),
        LanMIoTSwitchDescription(
            name="Child lock",
            siid=5,
            piid=7,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            available_depend_on_other_key_state=True,
            depend_key="Washer State",
            depend_key_judge_state="2",
            turn_on_key=1,
            turn_off_key=0,
        ),
        LanMIoTSwitchDescription(
            name="Mute",
            siid=5,
            piid=8,
            icon="mdi:volume-mute",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            turn_on_key=1,
            turn_off_key=0,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="Washer State",
            siid=5,
            piid=3,
            icon="mdi:washing-machine",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=,
            # native_precision=,
            options=["Off", "Standby", "Run", "Pause", "Fault", "Delay", "EOC", "E6"],
            # value_scale="",
        ),
        LanMIoTSensorDescription(
            name="Remaining Time",
            siid=4,
            piid=3,
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        LanMIoTSensorDescription(
            name="5.4 Total process",
            siid=5,
            piid=4,
            icon="mdi:progress-clock",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        LanMIoTSensorDescription(
            name="Wash Process",
            siid=5,
            piid=5,
            icon="mdi:progress-clock",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=,
            # native_precision=,
            options=["0:Wash", "1:Wash", "2:Wash", "3:Wash", "4:Rinse", "5:Spin", "6:None", "7:None", "8:None"],
            # value_scale="",
        ),
        LanMIoTSensorDescription(
            name="Error Code",
            siid=5,
            piid=6,
            icon="mdi:alert-circle-outline",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        LanMIoTSensorDescription(
            name="6.1 Cycle",
            siid=6,
            piid=1,
            icon="mdi:tune-variant",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.HOURS,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Program",
            siid=2,
            piid=3,
            icon="mdi:tune-variant",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["0.Daily Wash 日常洗", "1.Quick Wash 快速洗", "2.Baby Care 婴童洗", "3.Boiling 高温洗",
                     "4.Underwear 内衣洗", "5.Spin 单脱水", "6.Drum Clean 桶自洁", "7.User Define 自定义",
                     "8.Mite Removal 除螨洗", "9.Rinse And Spin 漂脱洗", "10.Dry 桶风干", "11.Soak 浸泡洗",
                     "12.Silk 真丝洗", "13.Down Coat 羽绒洗", "14.Intensive 强力洗", "15.Towel 毛巾洗",
                     "16.Sock 袜子专洗"],
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
        ),
        LanMIoTSelectDescription(
            name="Dirty detial",
            siid=6,
            piid=8,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["0 - 无", "1 - 婴儿食物", "2 - 泥土渍", "3 - 草莓渍", "4 - 巧克力渍", "5 - 衣领",
                     "6 - 烹饪油", "7 - 蛋渍", "8 - 果渍", "9 - 草渍", "10 - 奶渍"],
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
        ),
        LanMIoTSelectDescription(
            name="Wash temperature",
            siid=6,
            piid=3,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["0 - 常温", "1 - 20°C", "2 - 30°C",
                     "3 - 40°C", "4 - 60°C", "5 - 80°C"],
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
        ),
        LanMIoTSelectDescription(
            name="Rinse times",
            siid=6,
            piid=6,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["0: --", "1: 1次", "2: 2次", "3: 3次", "4: 4次", "5: 5次"],
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
        ),
        LanMIoTSelectDescription(
            name="Water level",
            siid=6,
            piid=7,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["0 - ", "1 - 1档", "2 - 2档", "3 - 3档",
                     "4 - 4档", "5 - 5档", "6 - 6档", "7 - 7档", "8 - 8档"],
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
        ),
    ],
    Platform.BUTTON: [
        LanMIoTButtonDescription(
            name="Start | Pause",
            siid=2,
            aiid=2,
            icon="mdi:play-pause",
            # device_class=,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            available_depend_on_other_key_state=True,
            depend_key="Power",
            depend_key_judge_state="1",
            method="async_press_minij_washer_start_pause",
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="Scheduled Delay",
            siid=4,
            piid=2,
            icon="mdi:calendar-clock",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            native_min_value=0,
            native_max_value=24,
            native_step=1,
            available_depend_on_other_key_state=True,
            depend_key="Washer State",
            depend_key_judge_state="1",
        ),
    ],
    NO_SETUP_ENTRY: [
    ],
}


FEATURE_DAYANG_MOSQ_QQTQ4 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Switch",
            siid=2,
            piid=1,
            icon="mdi:waves-arrow-up",
            device_class=SwitchDeviceClass.SWITCH
        ),
    ],
    Platform.LIGHT: [
        LanMIoTLightDescription(
            name="Light",
            siid=3,
            piid=1,
            icon="mdi:wall-sconce-round",
            # supported_features={ColorMode.ONOFF}
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Timer",
            siid=3,
            piid=2,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["Close", "3 Hours", "8 Hours", "12 Hours"],
            available_depend_on_other_key_state=True,
            depend_key="Switch",
            depend_key_judge_state="True",
        ),
    ],
}


FEATURE_DMAKER_FAN_P10 = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="Sound Enabled",
            siid=2,
            piid=8,
            icon="mdi:volume-high",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Child Lock",
            siid=3,
            piid=1,
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        LanMIoTSwitchDescription(
            name="Indicator LED",
            siid=2,
            piid=7,
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="Oscillation Angle",
            siid=2,
            piid=5,
            icon="mdi:rotate-orbit",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            value_mapping = {30: "30°", 60: "60°", 90: "90°", 120: "120°", 140: "140°"},
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="Auto Off Delay",
            siid=2,
            piid=6,
            icon="mdi:timer-outline",
            device_class=NumberDeviceClass.DURATION,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=0,
            native_max_value=480,
            native_step=1,
            available_depend_on_other_key_state=True,
            depend_key="Fan",
            depend_key_judge_state="True",
        ),
    ],
    Platform.FAN: [
        LanMIoTFanDescription(
            name="Fan",
            siid=2,
            piid=1,
            icon="mdi:fan",
            supported_features=(
                FanEntityFeature.SET_SPEED
                | FanEntityFeature.OSCILLATE
                | FanEntityFeature.DIRECTION
                | FanEntityFeature.PRESET_MODE
                | FanEntityFeature.TURN_OFF
                | FanEntityFeature.TURN_ON
            ),
            preset_modes = [
                PresetMode.PRESET_STRAIGHT,
                PresetMode.PRESET_NATURAL,
            ],
        ),
    ],
    # Platform.BUTTON: [
    #     LanMIoTButtonDescription(
    #         name="Manual Swing Left",
    #         siid=2,
    #         aiid=1,
    #         icon="mdi:arrow-left-thin",
    #         # device_class=,
    #         # entity_category=EntityCategory.CONFIG,
    #         # entity_registry_enabled_default=False,
    #         available_depend_on_other_key_state=True,
    #         depend_key="Fan",
    #         depend_key_judge_state="True",
    #         method="async_press_dmaker_fan_swing_angle",
    #     ),
    #     LanMIoTButtonDescription(
    #         name="Manual Swing Right",
    #         siid=2,
    #         aiid=2,
    #         icon="mdi:arrow-right-thin",
    #         # device_class=,
    #         # entity_category=EntityCategory.CONFIG,
    #         # entity_registry_enabled_default=False,
    #         available_depend_on_other_key_state=True,
    #         depend_key="Fan",
    #         depend_key_judge_state="True",
    #         method="async_press_dmaker_fan_swing_angle",
    #     ),
    # ],
    NO_SETUP_ENTRY: [
        # LanMIoTNoSetupEntryDescription(
        #     name="fan_level",
        #     siid=2,
        #     piid=2,
        # ),
        LanMIoTNoSetupEntryDescription(
            name="preset_mode",
            siid=2,
            piid=3,
        ),
        LanMIoTNoSetupEntryDescription(
            name="swing_mode",
            siid=2,
            piid=4,
        ),
        # LanMIoTNoSetupEntryDescription(
        #     name="set_move",
        #     siid=2,
        #     piid=9,
        # ),
        LanMIoTNoSetupEntryDescription(
            name="fan_speed",
            siid=2,
            piid=10,
        ),
    ],
}



@dataclass
class MiioRequiredKeyMixin:
    """A class that describes Miio entities."""

    available_depend_on_other_key_state: bool = False
    depend_key: str = ""
    depend_key_judge_state: Union[str, List[str]] = ""
    # HA requires 'key' in all EntityDescription subclasses, even if unused
    key: str = "unused"

@dataclass
class MiioSwitchDescription(SwitchEntityDescription, MiioRequiredKeyMixin):
    """A class that describes switch entities."""

    """Command dictionary keys:
    - "method": custom entity method name
    - "pre_command": optional command run before primary command
    - "command": primary device command callable
    """
    on_method: dict[str, Callable] = field(
        default_factory=lambda: {
            "command": lambda dev: dev.on()
        }
    )
    off_method: dict[str, Callable] = field(
        default_factory=lambda: {
            "command": lambda dev: dev.off()
        }
    )
    mutually_exclusive_group: Optional[str] = None

@dataclass
class MiioSensorDescription(SensorEntityDescription, MiioRequiredKeyMixin):
    """A class that describes sensor entities."""

    value_scale: int | None = None
    orig_options: list | None = None
    method: str = ""

@dataclass
class MiioBinarySensorDescription(BinarySensorEntityDescription, MiioRequiredKeyMixin):
    """A class that describes binary sensor entities."""

    # method: str = ""
    state_method: Callable[[Any], bool] = lambda state: False  # Default to False


@dataclass
class MiioTextDescription(TextEntityDescription, MiioRequiredKeyMixin):
    """A class that describes binary sensor entities."""


@dataclass
class MiioLightDescription(LightEntityDescription, MiioRequiredKeyMixin):
    """A class that describes light entities."""

    method_on: str = ""
    method_off: str = ""
    supported_features: int = 0
    supported_color_modes: set[ColorMode] = field(default_factory=lambda: {ColorMode.ONOFF})
    default_color_mode: ColorMode = ColorMode.ONOFF

    # brightness: int | None = None
    # color_mode: ColorMode | str | None = None
    # color_temp_kelvin: int | None = None
    # effect_list: list[str] | None = None
    # effect: str | None = None
    # hs_color: tuple[float, float] | None = None
    # max_color_temp_kelvin: int | None = None
    # min_color_temp_kelvin: int | None = None
    # rgb_color: tuple[int, int, int] | None = None
    # rgbw_color: tuple[int, int, int, int] | None = None
    # rgbww_color: tuple[int, int, int, int, int] | None = None
    # supported_color_modes: set[ColorMode] | set[str] | None = None
    # supported_features: LightEntityFeature = LightEntityFeature(0)
    # xy_color: tuple[float, float] | None = None


@dataclass
class MiioNumberDescription(NumberEntityDescription, MiioRequiredKeyMixin):
    """A class that describes number entities."""

    method: dict[str, Callable] = field(
        default_factory=lambda: {
            "command": "",
            "args_template": lambda v: [int(v)],
        }
    )


@dataclass
class MiioSelectDescription(SelectEntityDescription, MiioRequiredKeyMixin):
    """A class that describes select entities."""

    value_mapping: Optional[Dict[Any, str]] = field(default=None)
    # value_mapping: Dict[Any, str] = field(default_factory=dict)
    command: str | None = None


@dataclass
class MiioFanDescription(FanEntityDescription, MiioRequiredKeyMixin):
    """A class that describes fan entities."""

    supported_features: FanEntityFeature = FanEntityFeature(0)

    # preset_modes_map: dict | None = None
    preset_modes: list | None = None
    mutually_exclusive_group: Optional[str] = None


@dataclass
class MiioCoverDescription(CoverEntityDescription, MiioRequiredKeyMixin):
    """A class that describes cover entities."""


@dataclass
class MiioButtonDescription(ButtonEntityDescription, MiioRequiredKeyMixin):
    """A class that describes button entities."""

    method: str = ""
    # error_message: str = ""


@dataclass
class MiioAlarmControlPanelDescription(AlarmControlPanelEntityDescription, MiioRequiredKeyMixin):
    """A class that describes alarm control panel entities."""

    supported_features: AlarmControlPanelEntityFeature = AlarmControlPanelEntityFeature(0)
    code_arm_required: bool = False


@dataclass
class MiioMediaPlayerDescription(MediaPlayerEntityDescription, MiioRequiredKeyMixin):
    """A class that describes media player entities."""

    supported_features: MediaPlayerEntityFeature = MediaPlayerEntityFeature(0)
    media_content_type: MediaType | str | None = None
    app_name: str | None = None


@dataclass
class MiioClimateDescription(ClimateEntityDescription, MiioRequiredKeyMixin):
    """A class that describes Climate entities."""

    fan_modes: list | None = None
    hvac_modes: list | None = None
    preset_modes: list | None = None
    swing_modes: list | None = None
    max_temp: float | None = None
    min_temp: float | None = None
    supported_features: ClimateEntityFeature = ClimateEntityFeature(0)
    target_temperature_step: float | None = None
    temperature_unit: str = UnitOfTemperature.CELSIUS


@dataclass
class MiioVacuumDescription(EntityDescription, MiioRequiredKeyMixin):
    """A class that describes Vacuum entities."""


@dataclass
class MiioNoSetupEntryDescription(EntityDescription, MiioRequiredKeyMixin):
    """A class that describes no setup entities."""




FEATURE_YUNMI_WATERPURI_LX5 = {
    Platform.SENSOR: [
        MiioSensorDescription(
            key="tds_out",
            name="Purified Water TDS",
            icon="mdi:water-check",
            # device_class=SensorDeviceClass.WATER,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement="mg/L",
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
        # MiioSensorDescription(
        #     key="tds_in",
        #     name="TDS in water",
        #     icon="mdi:water-alert-outline",
        #     # device_class=,
        #     # entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     native_unit_of_measurement="mg/L",
        #     state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        # ),
        # MiioSensorDescription(
        #     key="rinse",
        #     name="Rinse Status",
        #     icon="mdi:pipe-valve",
        #     # device_class=,
        #     # entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement="mg/L",
        #     # state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        # ),
        MiioSensorDescription(
            key="run_status",
            name="Error Code",
            icon="mdi:alert-circle-outline",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement="mg/L",
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            options=["No Error", "Error Code 1", "Error Code 2", "Error Code 3", "Error Code 4", "Error Code 5"],
        ),
        MiioSensorDescription(
            key="temperature",
            name="Water temperature",
            icon="mdi:thermometer-water",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
        # MiioSensorDescription(
        #     key="f1_usedflow",
        #     name="3in1 Filter Filter Usage",
        #     icon="mdi:filter",
        #     device_class=SensorDeviceClass.WATER,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     native_unit_of_measurement=UnitOfVolume.LITERS,
        #     state_class=SensorStateClass.TOTAL_INCREASING,
        #     # native_precision=,
        #     # options=[],
        # ),
        # MiioSensorDescription(
        #     key="f2_usedflow",
        #     name="RO Filter Used Flow",
        #     icon="mdi:waves-arrow-right",
        #     device_class=SensorDeviceClass.VOLUME,
        #     # entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     native_unit_of_measurement=UnitOfVolume.LITERS,
        #     state_class=SensorStateClass.TOTAL_INCREASING,
        #     # native_precision=,
        #     # options=[],
        # ),
        # MiioSensorDescription(
        #     key="f2_usedtime",
        #     name="RO Filter Used Time",
        #     icon="mdi:timer-play-outline",
        #     # device_class=SensorDeviceClass.DURATION,
        #     # entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     native_unit_of_measurement=UnitOfTime.HOURS,
        #     state_class=SensorStateClass.TOTAL_INCREASING,
        #     # native_precision=,
        #     # options=[],
        # ),
    ],
}


'''
{
    'nighttime': 'disable|220000|060000|0', 
    'power': 'off', 
    'temperature': 20, 
    'humidity': 63, 
    'bh_delayoff': 0, 
    'bright': 100, 
    'ct': 4000, 
    'delayoff': 0, 
    'nl_br': 100, 
    'swing_angle': 0, 
    'fan_speed_idx': 11112, 
    'aim_temp': 45, 
    'bh_mode': 'bh_off', 
    'swing_action': 'swing', 
    'light_mode': 'daylight'
}
'''
FEATURE_YEELINK_BHF_LIGHT_V1 = {
    Platform.FAN: [
        MiioFanDescription(
            key="virtual_warmwind",
            name="Warm Air Mode",
            icon="mdi:heat-wave",
            # speed_count=3,
            supported_features=(
                # FanEntityFeature.SET_SPEED |
                FanEntityFeature.PRESET_MODE |
                FanEntityFeature.OSCILLATE |
                FanEntityFeature.TURN_ON |
                FanEntityFeature.TURN_OFF
            ),
            # preset_modes_map = {
            #     FanMode.FAN_LOW: 0,
            #     FanMode.FAN_MEDIUM: 1,
            #     FanMode.FAN_HIGH: 2,
            # },
            preset_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
            ],
            mutually_exclusive_group="yeelink_bhf_light_v1_mode",
        ),
        MiioFanDescription(
            key="virtual_venting",
            name="Ventilation Mode",
            icon="mdi:fan-speed-3",
            # speed_count=4,
            supported_features=(
                # FanEntityFeature.SET_SPEED |
                FanEntityFeature.PRESET_MODE |
                FanEntityFeature.TURN_ON |
                FanEntityFeature.TURN_OFF
            ),
            # preset_modes_map = {
            #     FanMode.FAN_LOW: 0,
            #     FanMode.FAN_MEDIUM: 1,
            #     FanMode.FAN_HIGH: 2,
            #     FanMode.FAN_FIERCE: 9,
            # },
            preset_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
                FanMode.FAN_FIERCE,
            ],
            mutually_exclusive_group="yeelink_bhf_light_v1_mode",
        ),
        MiioFanDescription(
            key="virtual_drying",
            name="Bathroom Dry Mode",
            icon="mdi:fan-auto",
            # speed_count=3,
            supported_features=(
                # FanEntityFeature.SET_SPEED |
                FanEntityFeature.PRESET_MODE |
                FanEntityFeature.OSCILLATE |
                FanEntityFeature.TURN_ON |
                FanEntityFeature.TURN_OFF
            ),
            # preset_modes_map = {
            #     FanMode.FAN_LOW: 0,
            #     FanMode.FAN_MEDIUM: 1,
            #     FanMode.FAN_HIGH: 2,
            # },
            preset_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
            ],
            mutually_exclusive_group="yeelink_bhf_light_v1_mode",
        ),
        MiioFanDescription(
            key="virtual_drying_cloth",
            name="Clothes Drying Mode",
            icon="mdi:tshirt-crew-outline",
            # speed_count=3,
            supported_features=(
                # FanEntityFeature.SET_SPEED |
                FanEntityFeature.PRESET_MODE |
                FanEntityFeature.OSCILLATE |
                FanEntityFeature.TURN_ON |
                FanEntityFeature.TURN_OFF
            ),
            # preset_modes_map = {
            #     FanMode.FAN_LOW: 0,
            #     FanMode.FAN_MEDIUM: 1,
            #     FanMode.FAN_HIGH: 2,
            # },
            preset_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
            ],
            mutually_exclusive_group="yeelink_bhf_light_v1_mode",
        ),
        MiioFanDescription(
            key="virtual_coolwind",
            name="Airflow Mode",
            icon="mdi:fan",
            # speed_count=3,
            supported_features=(
                # FanEntityFeature.SET_SPEED |
                FanEntityFeature.PRESET_MODE |
                FanEntityFeature.OSCILLATE |
                FanEntityFeature.TURN_ON |
                FanEntityFeature.TURN_OFF
            ),
            # preset_modes_map = {
            #     FanMode.FAN_LOW: 0,
            #     FanMode.FAN_MEDIUM: 1,
            #     FanMode.FAN_HIGH: 2,
            # },
            preset_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
            ],
            mutually_exclusive_group="yeelink_bhf_light_v1_mode",
        ),
    ],
    Platform.LIGHT: [
        MiioLightDescription(
            key="power",
            name="Main Light",
            icon="mdi:wall-sconce-flat",
            # supported_features=3,
            supported_color_modes={ColorMode.COLOR_TEMP},
            default_color_mode=ColorMode.COLOR_TEMP,
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
        MiioLightDescription(
            key="virtual_power",
            name="Night Light",
            icon="mdi:weather-night",
            supported_color_modes={ColorMode.BRIGHTNESS},
            default_color_mode=ColorMode.BRIGHTNESS,
            # supported_features=1
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="bh_mode",
            name="Current Fan Mode",
            icon="mdi:fan",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            # state_class=,
            # native_precision=,
            orig_options=["warmwind", "venting", "drying",
                          "drying_cloth", "coolwind", "bh_off"],
            options=["Warm wind", "Venting", "Drying",
                     "Drying Cloth", "Cool wind", "Off"],
            # value_mapping={"warmwind":"Warm wind","venting":"Venting","drying":"Drying","drying_cloth":"Drying Cloth","coolwind":"Cool wind","bh_off":"Off"},
        ),
        MiioSensorDescription(
            key="temperature",
            name="Temperature",
            # icon="mdi:thermometer",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
        MiioSensorDescription(
            key="humidity",
            name="Humidity",
            # icon="mdi:water-percent",
            device_class=SensorDeviceClass.HUMIDITY,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=PERCENTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
        ),
        MiioSensorDescription(
            key="bh_delayoff",
            name="Fan Auto-Off Timer",
            # icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=0,
            # native_max_value=6500,
            # native_step=1,
            # method="async_set_delay_off",
        ),
        MiioSensorDescription(
            key="delayoff",
            name="Light Auto-Off Timer",
            icon="mdi:timer-outline",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=0,
            # native_max_value=6500,
            # native_step=1,
        ),
        # Delayed-off timer can only be set while the light is powered on
        MiioSensorDescription(
            key="nighttime",
            name="Night Light Setting",
            icon="mdi:timer-outline",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.HOURS,
            # native_min_value=0,
            # native_max_value=100,
            # native_step=1,
        ),
    ],
    Platform.NUMBER: [
        MiioNumberDescription(
            key="swing_angle",
            name="Swing angle",
            icon="mdi:angle-acute",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=DEGREE,
            native_min_value=60,
            native_max_value=115,
            native_step=1,
            method={
              "command":"set_swing",
              "args_template": lambda v: ["angle", int(v)],
            },
        ),
        MiioNumberDescription(
            key="aim_temp",
            name="Warm wind Target temperature",
            icon="mdi:thermometer-chevron-up",
            device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            native_min_value=30,
            native_max_value=45,
            native_step=1,
            method={
                "command": "set_temp",
                "args_template": lambda v: [int(v)],
            },
        ),
    ],
    NO_SETUP_ENTRY: [
        MiioNoSetupEntryDescription(
            key="swing_action",
            name="Swing mode",
        ),
        MiioNumberDescription(
            key="bright",
            name="Light brightness",
            # icon="mdi:brightness-6",
            # # device_class=,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=1,
            # native_max_value=100,
            # native_step=1,
        ),
        MiioNumberDescription(
            key="ct",
            name="Light color temperature",
            # # icon="mdi:power-socket-au",
            # # device_class=,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=2700,
            # native_max_value=6500,
            # native_step=1,
        ),
        MiioNumberDescription(
            key="nl_br",
            name="Nightlight brightness",
            # # icon="mdi:power-socket-au",
            # # device_class=,
            # entity_category=EntityCategory.CONFIG,
            # # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=0,
            # native_max_value=100,
            # native_step=1,
        ),
        MiioNumberDescription(
            key="fan_speed_idx",
            name="Fan speed",
            # icon="mdi:fan",
            # # device_class=,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=,
            # native_min_value=1,
            # native_max_value=3,
            # native_step=1,
        ),
        MiioSelectDescription(
            key="light_mode",
            name="Light mode",
            # icon="mdi:water-thermometer",
            # entity_category=EntityCategory.CONFIG,
            # # entity_registry_enabled_default=False,
            # # orig_options=["daylight", "nightlight"],
            # # options=["Day ligh", "Night light"],
            # value_mapping={"daylight":"Day ligh","nightlight":"Night light"},
        ),

    ],
}


FEATURE_YEELINK_LIGHT_PANEL1 = {
    Platform.LIGHT: [
        MiioLightDescription(
            key="power",
            name="Main Light",
            icon="mdi:wall-sconce-flat",
            # supported_features=3
            # supported_color_modes={ColorMode.BRIGHTNESS},
            # default_color_mode=ColorMode.BRIGHTNESS,
            supported_color_modes={ColorMode.COLOR_TEMP},
            default_color_mode=ColorMode.COLOR_TEMP,
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
        MiioLightDescription(
            key="virtual_power",
            name="Night Light",
            icon="mdi:weather-night",
            # supported_features=1
            # supported_color_modes={ColorMode.ONOFF}
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="active_mode",
            name="Moon light",
            icon="mdi:weather-night",
            # device_class=BinarySensorDeviceClass.,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_1_on",
            state_method=lambda state: bool(int(state) == 1),
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="delayoff",
            name="Light Auto-Off Timer",
            icon="mdi:timer-outline",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # native_min_value=0,
            # native_max_value=6500,
            # native_step=1,
        ),
    #     MiioSensorDescription(
    #         key="nl_br",
    #         name = "Nightlight brightness",
    #         # icon="mdi:power-socket-au",
    #         # device_class=,
    #         entity_category=EntityCategory.DIAGNOSTIC,
    #         entity_registry_enabled_default=False,
    #         # native_unit_of_measurement=,
    #     ),
    #     MiioSensorDescription(
    #         key="ct",
    #         name = "Light color temperature",
    #         # icon="mdi:power-socket-au",
    #         # device_class=,
    #         entity_category=EntityCategory.DIAGNOSTIC,
    #         entity_registry_enabled_default=False,
    #         # native_unit_of_measurement=,
    #     ),
    ],
    NO_SETUP_ENTRY: [
        MiioNoSetupEntryDescription(
            key="ct",
            name="Light color temperature",
            # # icon="mdi:power-socket-au",
            # # device_class=,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=,
        ),
        MiioSensorDescription(
            key="bright",
            name="Light brightness",
            # # icon="mdi:brightness-6",
            # # device_class=,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # # native_unit_of_measurement=,
        ),
        MiioSensorDescription(
            key="nl_br",
            name="Nightlight brightness",
        #     # icon="mdi:power-socket-au",
        #     # device_class=,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=,
        ),
    ],
}


'''
{
    'child_lock': 0, 
    'wash_temp': 60, 
    'wash_done_appointment': 0, 
    'wash_process': 3, 
    'left_time': 3178, 
    'wash_status': 2, 
    'freshdry_interval': 8, 
    'run_status': 512, 
    'power': 1, 
    'program': 0}
'''
FEATURE_VIOMI_DISHWASHER_M02 = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_0",
            name="Normal Wash",
            icon="mdi:dishwasher",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [0])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_1",
            name="Eco Wash",
            icon="mdi:leaf",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [1])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_2",
            name="Quick Wash",
            icon="mdi:dishwasher",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [2])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_3",
            name="Heavy Duty Wash",
            icon="mdi:weight-lifter",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [3])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_4",
            name="Glass Wash",
            icon="mdi:glass-wine",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [4])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="virtual_dishwasher_m02_program_7",
            name="Sanitize Wash",
            icon="mdi:bacteria",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            mutually_exclusive_group="dishwasher_m02_programs",
            on_method={"command": lambda dev: dev.send("set_program", [7])},
            off_method={"command": lambda dev: dev.send("set_wash_status", [1])},
        ),
        MiioSwitchDescription(
            key="child_lock",
            name="Child lock",
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"method": "_child_lock_on"},
            off_method={"method": "_child_lock_off"},
        ),
        MiioSwitchDescription(
            key="freshdry_interval",
            name="Fresh Keep Interval",
            icon="mdi:fan-clock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_freshdry_interval_t", [8])},
            off_method={"command": lambda dev: dev.send("set_freshdry_interval_t", [0])},
        ),
    ],
    Platform.NUMBER: [
        MiioNumberDescription(
            key="freshdry_interval",
            name="Fresh Keep Interval",
            icon="mdi:fan-clock",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=,
            native_min_value=0,
            native_max_value=255,
            native_step=1,
            method={
              "command":"set_freshdry_interval_t",
              "args_template": lambda v: [int(v)],
            },
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="wash_status",
            name="Operation Status",
            icon="mdi:dishwasher",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            options=["Off", "Idle", "Running", "Paused",
                     "Completed", "Delayed", "Fresh Keep"],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="wash_process",
            name="Wash Cycle Stage",
            icon="mdi:rotate-3d-variant",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            options=["Standby", "Pre-Wash", "Main Wash", "Rining", "Drying"],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="program",
            name="Selected Program",
            icon="mdi:playlist-check",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=["Normal", "Eco", "Quick", "Heavy Duty",
                     "Glass Care", "Unknown 5", " Unknown 6", "Sanitize"],
            # command="",
        ),
        MiioSensorDescription(
            key="left_time",
            name="Time Remaining",
            icon="mdi:timer-sand",
            device_class=SensorDeviceClass.DURATION,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.SECONDS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=,
            # value_scale="",
        ),
        MiioSensorDescription(
            key="run_status",
            name="Error Status",
            icon="mdi:alert-circle",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.SECONDS,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=,
            # value_scale="",
            method="_dishwasher_m02_error_status"
        ),
        MiioSensorDescription(
            key="wash_temp",
            name="Water Temperature",
            icon="mdi:thermometer-water",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="wash_done_appointment",
            name="Scheduled Start In",
            icon="mdi:clock-start",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
        ),
        # MiioSensorDescription(
        #     key="freshdry_interval",
        #     name="Fresh Keep Interval",
        #     icon="mdi:fan-clock",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     # state_class=SensorStateClass.MEASUREMENT,
        # ),
    ],
    # Platform.SELECT: [
    #     MiioSelectDescription(
    #         key="program",
    #         name="Program",
    #         icon="mdi:menu-open",
    #         # entity_category=EntityCategory.CONFIG,
    #         # entity_registry_enabled_default=False,
    #         value_mapping={0:"Basic", 1:"EnergySaving", 2:"QuickWash", 3:"Intensive",
    #                  4:"Glass", 5:"5_Unknown", 6:"6_Unknown", 7:"Disinfecting"},
    #         # command="",
    #     ),
    # ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="run_status",
            name="Door",
            icon="mdi:chart-ppf",
            device_class=BinarySensorDeviceClass.DOOR,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_dishwasher_door",
            state_method=lambda state: bool(state & (1 << 7)),
        ),
        MiioBinarySensorDescription(
            key="power",
            name="Power",
            icon="mdi:dishwasher",
            device_class=BinarySensorDeviceClass.POWER,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # method="async_1_on",
            state_method=lambda state: bool(int(state) == 1),
        ),
    ],
    Platform.BUTTON: [
        MiioButtonDescription(
            key="virtual_pause",
            name="Pause | Continue",
            icon="mdi:play-pause",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_press_viomi_dishwasher_pause_continue",
            # error_message="Pause dishwasher failed",
            available_depend_on_other_key_state = True,
            depend_key = "wash_status",
            depend_key_judge_state = [2,3,4,5],
        ),
    ],
    NO_SETUP_ENTRY: [
    ],
}


FEATURE_VIOMI_WASHER_U2 = {
    Platform.SENSOR: [
        MiioSensorDescription(
            key="run_status",
            name="Error Code",
            icon="mdi:alert-circle-outline",
            # device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
        MiioSensorDescription(
            key="wash_process",
            name="Wash Process",
            icon="mdi:progress-clock",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            options=["0:关机", "1:待机", "2:检查中", "3:检查暂停", "4:预约", "5:浸泡运行", "6:浸泡暂停", "7:洗涤运行", "8:洗涤暂停", "9:漂洗运行",
                     "10:漂洗暂停", "11:脱水运行", "12:脱水暂停", "13:除菌运行", "14:除菌暂停", "15:烘干运行", "16:烘干暂停", "17:洗衣完成",
                     "18:冷却中", "19:防皱中", "20:请取衣", "21:结束中", "22:清理中", "23:准备中", "24:准备中暂停", "25:称重运行", "26:称重暂停", "27:停机"],
            # options = ["Off", "Standby", "Checking", "Paused (Check)", "Scheduled", "Soaking", "Paused (Soak)", "Washing", "Paused (Wash)", "Rinsing",
            #         "Paused (Rinse)", "Spinning", "Paused (Spin)", "Sterilizing", "Paused (Sterilize)", "Drying", "Paused (Dry)", "Completed", "Cooling",
            #         "Anti-Wrinkle", "Take Out Clothes", "Ending", "Cleaning", "Preparing", "Paused (Prepare)", "Weighing", "Paused (Weigh)", "Stopped"],
        ),
        # MiioSensorDescription(
        #     key="wash_status",
        #     name="Wash status (NoUse)",
        #     # icon="mdi:power-socket-au",
        #     # device_class=SensorDeviceClass.ENUM,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # options = [],
        # ),
        MiioSensorDescription(
            key="remain_time",
            name="Remaining Time",
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=,
            # value_scale="",
        ),
        MiioSensorDescription(
            key="appoint_time",
            name="Scheduled Delay",
            icon="mdi:calendar-clock",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
        ),
        MiioSensorDescription(
            key="rinse_time",
            name="Rinse Count",
            icon="mdi:counter",
            # device_class=SensorDeviceClass.DURATION,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=,
            # value_scale="",
        ),
        MiioSensorDescription(
            key="program",
            name="Program",
            icon="mdi:tune-variant",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            orig_options=["goldenwash", "cottons", "super_quick", "BigWash", "shirts", "jeans", "wool",
                          "down", "silk", "CoPro", "rinse_spin", "spin", "drumclean", "SoWash", "BoWash", "Dry"],
            options=["Gold Wash 黄金洗", "Cotton 棉织物", "Super Quick 超快洗", "Heavy Wash 大物洗", "Shirt 衬衣",
                     "Jeans 牛仔", "Wool 羊毛", "Down Coat 羽绒", "Silk 丝绸", "Color Protection 护色",
                     "Rinse Spin 漂脱", "Spin 单脱", "Drum Clean 洁筒洗", "Soak Wash 浸泡洗", "Boiling 煮洗",
                     "Dry 单烘干"],
        ),
        MiioSensorDescription(
            key="water_temp",
            name="Water temperature",
            icon="mdi:coolant-temperature",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            orig_options=[0, 20, 30, 40, 60, 80, 90],
            options=["Normal", "20°C", "30°C", "40°C", "60°C", "80°C", "90°C"],
        ),
        MiioSensorDescription(
            key="spin_level",
            name="Spin Speed",
            icon="mdi:rotate-right",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            orig_options=[0, 400, 600, 800, 1000, 1200, 1400],
            options=["No Spin", "400 rpm", "600 rpm", "800 rpm", "1000 rpm", "1200 rpm", "1400 rpm"],
        ),
        MiioSensorDescription(
            key="DryMode",
            name="Drying Mode",
            icon="mdi:tumble-dryer",
            device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            orig_options=[0, 46086, 7681, 15361, 23041, 30721, 46081, 61441],
            options=["No Drying", "Auto", "30 min", "1 hrr", "1.5 hr", "2 hr", "3 hr", "4 hr"],
        ),
        MiioSensorDescription(
            key="WashTime",
            name="Wash Duration",
            icon="mdi:water-sync",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
        ),
    ],
    # Platform.NUMBER: [
    #     MiioNumberDescription(
    #         key="rinse_time",
    #         name="Rinse times",
    #         # icon="mdi:power-socket-au",
    #         # device_class=,
    #         entity_category=EntityCategory.CONFIG,
    #         # entity_registry_enabled_default=False,
    #         # native_unit_of_measurement=UnitOfTime.MINUTES,
    #         native_min_value=1,
    #         native_max_value=6,
    #         native_step=1,
    #     ),
    # ],
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="virtual_wash_process",
            name="Power",
            icon="mdi:power",
            device_class=SwitchDeviceClass.SWITCH,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_wash_action", [2])},
            off_method={"command": lambda dev: dev.send("set_wash_action", [3])},
        ),
        MiioSwitchDescription(
            key="child_lock",
            name="Child Lock",
            icon="mdi:lock",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_child_lock", [1])},
            off_method={"command": lambda dev: dev.send("set_child_lock", [0])},
        ),
    ],
    # Platform.SELECT: [
        # MiioSelectDescription(
        #     key="program",
        #     name="Program(mode)",
        #     icon="mdi:menu-open",
        #     entity_category=EntityCategory.CONFIG,
        # ),
        # MiioSelectDescription(
        #     key="water_temp",
        #     name="Water temperature",
        #     # icon="mdi:power-socket-au",
        #     device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.CONFIG,
        #     # entity_registry_enabled_default=False,
        #     # orig_options=[0, 10, 20, 30, 40, 60, 80],
        #     # options=["0", "Normal", "20", "30", "40", "60", "80"],
        #     value_mapping={0:"Normal",20:"20",30:"30",40:"40",60:"60",80:"80",90:"90"},
        # ),
        # MiioSelectDescription(
        #     key="spin_level",
        #     name="Spin Speed",
        #     icon="mdi:menu-open",
        #     entity_category=EntityCategory.CONFIG,
        #     # entity_registry_enabled_default=False,
        #     value_mapping={0:"No spin",400:"400 rpm",600:"600 rpm",800:"800 rpm",1000:"1000 rpm",1200:"1200 rpm",1400:"1400 rpm"},
        # ),
        # MiioSelectDescription(
        #     key="DryMode",
        #     name="Dry mode",
        #     icon="mdi:menu-open",
        #     entity_category=EntityCategory.CONFIG,
        #     # entity_registry_enabled_default=False,
        #     value_mapping={0:"No drying",46086:"Auto drying",7681:"0.5 hours",15361:"1 hour",23041:"1.5 hours",30721:"2 hours",46081:"3 hours",61441:"4 hours"},
        # ),
    # ],
}


FEATURE_CHUANGMI_PLUG_M1 = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="is_on",
            name="Plug",
            icon="mdi:power-plug-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        MiioSwitchDescription(
            key="led",
            name="Indicator LED",
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # method_on="async_set_led_on",
            # method_off="async_set_led_off",
            on_method={"command": lambda dev: dev.set_led(True)},
            off_method={"command": lambda dev: dev.set_led(False)},
        ),
    ],

    Platform.SENSOR: [
        MiioSensorDescription(
            key="temperature",
            name="Temperature",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
    ],

    NO_SETUP_ENTRY: [
    ],
}


FEATURE_CHUANGMI_PLUG_V3 = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="is_on",
            name="Plug",
            icon="mdi:power-plug-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
        MiioSwitchDescription(
            key="usb_power",
            name="USB",
            icon="mdi:usb-flash-drive-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # method_on="async_set_usb_power_on",
            # method_off="async_set_usb_power_off",
            on_method={"command": lambda dev: dev.usb_on()},
            off_method={"command": lambda dev: dev.usb_off()},
        ),
        MiioSwitchDescription(
            key="led",
            name="Indicator LED",
            icon="mdi:led-outline",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # method_on="async_set_led_on",
            # method_off="async_set_led_off",
            on_method={"command": lambda dev: dev.set_led(True)},
            off_method={"command": lambda dev: dev.set_led(False)},
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="temperature",
            name="Temperature",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="load_power",
            name="Load power",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.POWER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
    ],
    NO_SETUP_ENTRY: [
    ],
}


FEATURE_LUMI_GATEWAY_V3 = {
    Platform.SENSOR: [
        MiioSensorDescription(
            key="illumination",
            name="Illuminance",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ILLUMINANCE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            native_unit_of_measurement=LIGHT_LUX,
            state_class=SensorStateClass.MEASUREMENT,
        ),
    ],
    Platform.LIGHT: [
        MiioLightDescription(
            key="is_on",
            name="Light",
            icon="mdi:alarm-light-outline",
            # supported_features=17,
            supported_color_modes={ColorMode.HS},
            default_color_mode=ColorMode.HS,
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.ALARM_CONTROL_PANEL: [
        MiioAlarmControlPanelDescription(
            key="alarm",
            name="Alarm",
            icon="mdi:shield-home",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=AlarmControlPanelEntityFeature.ARM_AWAY,
        ),
    ],
    Platform.MEDIA_PLAYER: [
        MiioMediaPlayerDescription(
            key="current_status",
            name="Radio",
            icon="mdi:radio",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=(
                MediaPlayerEntityFeature.PLAY |
                MediaPlayerEntityFeature.PAUSE |
                MediaPlayerEntityFeature.VOLUME_SET |
                MediaPlayerEntityFeature.PREVIOUS_TRACK |
                MediaPlayerEntityFeature.NEXT_TRACK |
                MediaPlayerEntityFeature.SELECT_SOURCE |
                MediaPlayerEntityFeature.TURN_ON |
                MediaPlayerEntityFeature.TURN_OFF |
                MediaPlayerEntityFeature.PLAY_MEDIA
            ),
            media_content_type = MediaType.MUSIC,
            app_name = "ximalaya",
        ),
    ],
    NO_SETUP_ENTRY: [
    ],
}


FEATURE_LUMI_ACPARTNER_V3 = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="power_socket",
            name="Plug",
            icon="mdi:power-plug-outline",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # method_on="async_socket_on",
            # method_off="async_socket_off",
            on_method={"command": lambda dev: dev.ac_v3.socket_on()},
            off_method={"command": lambda dev: dev.ac_v3.socket_off()},
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="load_power",
            name="Load power",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.POWER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
    ],
    # Platform.BINARY_SENSOR: [
    #     MiioBinarySensorDescription(
    #         key="is_on",
    #         name="AC is on",
    #         icon="mdi:air-conditioner",
    #         device_class=BinarySensorDeviceClass.RUNNING,
    #         # entity_category=EntityCategory.DIAGNOSTIC,
    #         entity_registry_enabled_default=False,
    #         method="async_true_on",
    #     ),
    #     MiioBinarySensorDescription(
    #         key="led",
    #         name="AC LED",
    #         icon="mdi:led-outline",
    #         device_class=BinarySensorDeviceClass.LIGHT,
    #         # entity_category=EntityCategory.DIAGNOSTIC,
    #         entity_registry_enabled_default=False,
    #         method="async_true_on",
    #     ),
    # ],
    Platform.ALARM_CONTROL_PANEL: [
        MiioAlarmControlPanelDescription(
            key="alarm",
            name="Alarm",
            icon="mdi:shield-home",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=AlarmControlPanelEntityFeature.ARM_AWAY,
        ),
    ],
    Platform.MEDIA_PLAYER: [
        MiioMediaPlayerDescription(
            key="current_status",
            name="Radio",
            icon="mdi:radio",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=(
                MediaPlayerEntityFeature.PLAY |
                MediaPlayerEntityFeature.PAUSE |
                MediaPlayerEntityFeature.VOLUME_SET |
                MediaPlayerEntityFeature.PREVIOUS_TRACK |
                MediaPlayerEntityFeature.NEXT_TRACK |
                MediaPlayerEntityFeature.SELECT_SOURCE |
                MediaPlayerEntityFeature.TURN_ON |
                MediaPlayerEntityFeature.TURN_OFF |
                MediaPlayerEntityFeature.PLAY_MEDIA
            ),
            media_content_type = MediaType.MUSIC,
            app_name = "ximalaya",
        ),
    ],
    Platform.CLIMATE: [
        MiioClimateDescription(
            key="virtual_status",
            name="AC",
            icon="mdi:air-conditioner",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=(
                ClimateEntityFeature.TARGET_TEMPERATURE
                # | ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
                # | ClimateEntityFeature.TARGET_HUMIDITY
                | ClimateEntityFeature.FAN_MODE
                # | ClimateEntityFeature.PRESET_MODE
                | ClimateEntityFeature.SWING_MODE
                | ClimateEntityFeature.TURN_OFF
                | ClimateEntityFeature.TURN_ON
                # | ClimateEntityFeature.SWING_HORIZONTAL_MODE
            ),
            min_temp = 16,
            max_temp = 30,
            hvac_modes = [
                # HVACMode.HEAT,
                HVACMode.COOL,
                HVACMode.AUTO,
                HVACMode.DRY,
                HVACMode.FAN_ONLY,
                HVACMode.OFF,
            ],
            fan_modes = [
                FanMode.FAN_LOW,
                FanMode.FAN_MEDIUM,
                FanMode.FAN_HIGH,
                FanMode.FAN_AUTO,
            ],
            swing_modes = [
                SwingMode.SWING_ON,
                SwingMode.SWING_OFF,
            ],
            target_temperature_step = 1,
            # current_temperature_sensor_entity_id = "sensor.bath_heater_temperature_a33a",
            # current_humidity_sensor_entity_id = "sensor.bath_heater_humidity_a33a",
        ),
    ],
    NO_SETUP_ENTRY: [
    ],
}


FEATURE_CHUNMI_JUICER_A1 = {
    Platform.SENSOR: [
        MiioSensorDescription(
            key="dict0",
            name="Status",
            icon="mdi:blender-outline",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # options=[],
            method="_decode_chunmi_juicer_status_id",
        ),
        MiioSensorDescription(
            key="dict1",
            name="Program",
            icon="mdi:function-variant",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="_decode_chunmi_program_data"
        ),
        MiioSensorDescription(
            key="dict2",
            name="Phase",
            icon="mdi:state-machine",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # options=[],
        ),
        MiioSensorDescription(
            key="dict3",
            name="Temperature",
            # icon="mdi:function-variant",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict4",
            name="Keep Warm Temperature",
            icon="mdi:thermometer",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            options=["off", "1_50°C", "2_60°C", "3_70°C", "4_80°C", "5_90°C"],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict5",
            name="Current Moto Speed",
            icon="mdi:rotate-360",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement="RPM",
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict6",
            name="Motor Level",
            icon="mdi:speedometer",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict7",
            name="Time remaining",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.SECONDS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict8",
            name="Pre-cook Delay",
            icon="mdi:clock-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.SECONDS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict9",
            name="Program Duration",
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.SECONDS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        MiioSensorDescription(
            key="dict10",
            name="Cooking Mode",
            # icon="mdi:function-variant",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        # MiioSensorDescription(
        #     key="dict11",
        #     name="Dict11",
        #     # icon="mdi:function-variant",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     # state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        # ),
        MiioSensorDescription(
            key="dict12",
            name="Fault",
            icon="mdi:alert-circle",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
        # MiioSensorDescription(
        #     key="dict13",
        #     name="Dict13",
        #     # icon="mdi:function-variant",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     # state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        # ),
        # MiioSensorDescription(
        #     key="dict17",
        #     name="Pause Time",
        #     # icon="mdi:function-variant",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        # ),
        # MiioSensorDescription(
        #     key="dict18",
        #     name="hotAlerCancel",
        #     # icon="mdi:function-variant",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     # state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        # ),
        # MiioSensorDescription(
        #     key="dict19",
        #     name="Dict19",
        #     # icon="mdi:function-variant",
        #     # device_class=SensorDeviceClass.TEMPERATURE,
        #     entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        #     # state_class=SensorStateClass.MEASUREMENT,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        # ),
    ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="dict14",
            name="Heating Included",
            icon="mdi:fire",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            state_method=lambda state: int(state) == 0
        ),
        MiioBinarySensorDescription(
            key="dict15",
            name="Cover Open",
            icon="mdi:train-car-hopper-covered",
            device_class=BinarySensorDeviceClass.TAMPER,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_0_on",
            state_method=lambda state: int(state) == 0
        ),
        MiioBinarySensorDescription(
            key="dict16",
            name="Container Present",
            icon="mdi:cup-outline",
            device_class=BinarySensorDeviceClass.PRESENCE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_0_on",
            state_method=lambda state: int(state) == 1
        ),
    ],
}


FEATURE_CHUNMI_COOKER_K1PRO1 = {
    Platform.SENSOR: [
        MiioSensorDescription(
            key="status",
            name="Status",
            icon="mdi:stove",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # options=[],
            method="_decode_chunmi_cooker_status_id",
        ),
        MiioSensorDescription(
            key="menu",
            name="Program",
            icon="mdi:function-variant",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="_decode_chunmi_program_data"
        ),
        MiioSensorDescription(
            key="phase",
            name="Phase",
            icon="mdi:state-machine",
            # device_class=SensorDeviceClass.ENUM,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # options=[],
        ),
        MiioSensorDescription(
            key="t_cook",
            name="Cooking duration",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="t_left",
            name="Time remaining",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
        ),
        # MiioSensorDescription(
        #     key="t_pre",
        #     name="Scheduled Completion Time",
        #     icon="mdi:calendar-clock",
        #     # device_class=SensorDeviceClass.DURATION,
        #     # entity_category=EntityCategory.DIAGNOSTIC,
        #     # entity_registry_enabled_default=False,
        #     # native_unit_of_measurement=UnitOfTime.MINUTES,
        #     # state_class=SensorStateClass.TOTAL_INCREASING,
        #     # native_precision=,
        #     # options=[],
        #     # value_scale="",
        #     method="_decode_scheduled_completion_time"
        # ),
        MiioSensorDescription(
            key="t_kw",
            name="Keep warm time",
            icon="mdi:circle-half-full",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            # state_class=SensorStateClass.TOTAL_INCREASING,
        ),
        MiioSensorDescription(
            key="taste",
            name="Taste",
            icon="mdi:chart-bell-curve",
            device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            options=["0:松软可口_软", "1:香糯适口_中", "2:劲道Q弹_硬", "3:未知", "4:未知"],
            # value_scale="",
            # method="_decode_cooker_data"
        ),
        MiioSensorDescription(
            key="rice",
            name="Rice name",
            icon="mdi:barley",
            # device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=[],
            # value_scale="",
            method="_decode_rice_id"
        ),
        MiioSensorDescription(
            key="favs",
            name="Favorite modes",
            icon="mdi:heart-outline",
            # device_class=SensorDeviceClass.ENUM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            # state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=[],
            # value_scale="",
            method="_decode_chunmi_favorite_modes"
        ),
        MiioSensorDescription(
            key="temp",
            name="Temperature",
            # icon="mdi:function-variant",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="t_start",
            name="Actual Start Time",
            # icon="mdi:function-variant",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="t_finish",
            name="Actual Finish Time",
            # icon="mdi:function-variant",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="errorcode",
            name="Fault",
            icon="mdi:alert-circle",
            # device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="fire",
            name="Fire",
            icon="mdi:fire",
            # device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            # state_class=SensorStateClass.MEASUREMENT,
        ),
    ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="autokw",
            name="Auto Keep Warm",
            icon="mdi:radiator",
            device_class=BinarySensorDeviceClass.HEAT,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_1_on",
            state_method=lambda state: int(state) == 1
        ),
        MiioBinarySensorDescription(
            key="c_enable",
            name="Lid Opened",
            icon="mdi:chart-ppf",
            device_class=BinarySensorDeviceClass.OPENING,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_1_on",
            state_method=lambda state: int(state) == 1
        ),
    ],
}


FEATURE_ZHIMI_AIR_CONDITIONER_MA1 = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="volume",
            name="Sound Enabled",
            icon="mdi:volume-high",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_volume_sw", ["on"])},
            off_method={"command": lambda dev: dev.send("set_volume_sw", ["off"])},
        ),
        MiioSwitchDescription(
            key="lcd_auto",
            name="LCD Auto",
            icon="mdi:brightness-auto",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_lcd_auto", ["on"])},
            off_method={"command": lambda dev: dev.send("set_lcd_auto", ["off"])},
        ),
        MiioSwitchDescription(
            key="ptc",
            name="PTC Heating Element",
            icon="mdi:heating-coil",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_ptc", ["on"])},
            off_method={"command": lambda dev: dev.send("set_ptc", ["off"])},
        ),
        MiioSwitchDescription(
            key="ptc_rt",
            name="Auxiliary Electric Heater",
            icon="mdi:heating-coil",
            device_class=SwitchDeviceClass.SWITCH,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            on_method={"command": lambda dev: dev.send("set_ptc_rt", ["on"])},
            off_method={"command": lambda dev: dev.send("set_ptc_rt", ["off"])},
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="temp_dec",
            name="Current Temperature",
            # icon="mdi:thermometer",
            device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            value_scale=10,
        ),
        MiioSensorDescription(
            key="ot_run_temp",
            name="Outdoor Running Temperature",
            icon="mdi:home-export-outline",
            device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
        MiioSensorDescription(
            key="ep_temp",
            name="Evaporator Pipe Temperature",
            icon="mdi:snowflake-thermometer",
            device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
        MiioSensorDescription(
            key="es_temp",
            name="Exhaust Side Temperature",
            icon="mdi:heat-wave",
            device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
        MiioSensorDescription(
            key="he_temp",
            name="Heating Element Temperature",
            icon="mdi:radiator",
            device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
        MiioSensorDescription(
            key="compressor_frq",
            name="Compressor Frequency (Hz)",
            icon="mdi:cog-refresh-outline",
            # device_class=SensorDeviceClass.TEMPERATURE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement="Hz",
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
        MiioSensorDescription(
            key="motor_speed",
            name="Fan Motor Speed (RPM)",
            icon="mdi:fan",
            # device_class=SensorDeviceClass.TEMPERATURE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            native_unit_of_measurement="RPM",
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # options=[],
            # value_scale=10,
        ),
    ],
    Platform.NUMBER: [
        MiioNumberDescription(
            key="vertical_rt",
            name="Swing angle",
            icon="mdi:angle-acute",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=DEGREE,
            native_min_value=0,
            native_max_value=60,
            native_step=1,
            method={
                "pre_command": [
                    {"command": "set_vertical", "args": ["off"]},
                ],
                "command": "set_ver_pos",
                "args_template": lambda v: [int(v)],
            },
        ),
        MiioNumberDescription(
            key="lcd_level",
            name="LCD Brightness Level",
            icon="mdi:brightness-5",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=DEGREE,
            native_min_value=0,
            native_max_value=5,
            native_step=1,
            method={
                "command": "set_lcd",
                "args_template": lambda v: [int(v)],
            },
        ),
        MiioNumberDescription(
            key="idle_timer",
            name="Idle timer",
            icon="mdi:timer-cancel-outline",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            # native_unit_of_measurement=DEGREE,
            native_min_value=0,
            native_max_value=28800,
            native_step=60,
            method={
                "command": "set_idle_timer",
                "args_template": lambda v: [int(v)],
            },
        ),
        MiioNumberDescription(
            key="open_timer",
            name="Open timer",
            icon="mdi:timer-play-outline",
            # device_class=,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            # native_unit_of_measurement=DEGREE,
            native_min_value=0,
            native_max_value=28800,
            native_step=60,
            method={
                "command": "set_open_timer",
                "args_template": lambda v: [int(v)],
            },
        ),
    ],
    Platform.CLIMATE: [
        MiioClimateDescription(
            key="virtual_status",
            name="AC",
            icon="mdi:air-conditioner",
            # device_class=CoverDeviceClass.GARAGE,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            supported_features=(
                ClimateEntityFeature.TARGET_TEMPERATURE
                # | ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
                # | ClimateEntityFeature.TARGET_HUMIDITY
                | ClimateEntityFeature.FAN_MODE
                | ClimateEntityFeature.PRESET_MODE
                | ClimateEntityFeature.SWING_MODE
                | ClimateEntityFeature.TURN_OFF
                | ClimateEntityFeature.TURN_ON
                # | ClimateEntityFeature.SWING_HORIZONTAL_MODE
            ),
            min_temp = 16,
            max_temp = 32,
            hvac_modes = [
                HVACMode.HEAT,
                HVACMode.COOL,
                HVACMode.AUTO,
                HVACMode.DRY,
                HVACMode.FAN_ONLY,
                HVACMode.OFF,
            ],
            fan_modes = [
                FanMode.FAN_SPEED1,
                FanMode.FAN_SPEED2,
                FanMode.FAN_SPEED3,
                FanMode.FAN_SPEED4,
                FanMode.FAN_SPEED5,
                FanMode.FAN_AUTO,
            ],
            preset_modes = [
                PresetMode.PRESET_NONE,
                PresetMode.PRESET_COMFORT,
                PresetMode.PRESET_SLEEP,
                PresetMode.PRESET_REST,
            ],
            swing_modes = [
                SwingMode.SWING_ON,
                SwingMode.SWING_OFF,
            ],
            target_temperature_step = 0.1,
        ),
    ],
    Platform.SELECT: [
        MiioSelectDescription(
            key="vertical_end",
            name="Vertical Swing Range",
            icon="mdi:angle-acute",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            # orig_options=["[0,20]", "[0,40]", "[0,60]"],
            # options=["0°", "20°", "40°", "60°"],
            value_mapping={0:"0°", 20:"20°", 40:"40°", 60:"60°"},
            # method={
            #     "command": "set_ver_range",
            #     "args_template": lambda option: [0, int(option.replace("°", ""))],
            # },
            command="set_ver_range"
        ),
    ],
    NO_SETUP_ENTRY: [
        MiioNoSetupEntryDescription(
            key="power",
            # name="Power",
        ),
        MiioNoSetupEntryDescription(
            key="mode",
            # name="HVAC mode",
        ),
        MiioNoSetupEntryDescription(
            key="st_temp_dec",
            # name="Target temperature",
        ),
        MiioNoSetupEntryDescription(
            key="speed_level",
            # name="Fan speed",
        ),
        MiioNoSetupEntryDescription(
            key="vertical_swing",
            # name="Swing",
        ),
        MiioNoSetupEntryDescription(
            key="silent",
            # name="Sieep",
        ),
        MiioNoSetupEntryDescription(
            key="comfort",
            # name="Comfort",
        ),
    ],
}


FEATURE_ROBOROCK_VACUUM_A23 = {
    Platform.VACUUM: [
        MiioVacuumDescription(
            key="vacuum",
            name="Vacuum",
            icon="mdi:robot-vacuum",
        ),
    ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="is_water_box_attached",
            name="Water Tank Attached",
            icon="mdi:cup-water",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_0_on",
            state_method=lambda state: state == True,
        ),
        MiioBinarySensorDescription(
            key="is_water_box_carriage_attached",
            name="Mop Pad Attached",
            icon="mdi:notification-clear-all",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_0_on",
            state_method=lambda state: state == True,
        ),
        MiioBinarySensorDescription(
            key="is_water_shortage",
            name="Water Shortage Detected",
            icon="mdi:water-alert",
            device_class=BinarySensorDeviceClass.PROBLEM,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # method="async_0_on",
            state_method=lambda state: state == True,
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="state",
            name="Status",
            icon="mdi:robot-vacuum",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.HOURS,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # value_scale=3600,
        ),
        MiioSensorDescription(
            key="battery",
            name="Battery Level",
            icon="mdi:battery",
            device_class=SensorDeviceClass.BATTERY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement="%",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="clean_area",
            name="Current Clean Area",
            icon="mdi:texture-box",
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement="m²",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="clean_time",
            name="Current Clean Duration",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            value_scale=60,
        ),
        MiioSensorDescription(
            key="last_clean_start",
            name="Last Clean Start",
            icon="mdi:clock-start",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        MiioSensorDescription(
            key="last_clean_end",
            name="Last Clean End",
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        MiioSensorDescription(
            key="last_clean_duration",
            name="Last Clean Duration",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            value_scale=60,
        ),
        MiioSensorDescription(
            key="last_clean_area",
            name="Last Clean Area",
            icon="mdi:texture-box",
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement="m²",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="filter_left",
            name="Filter Left",
            icon="mdi:air-filter",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="main_brush_left",
            name="Main Brush Left",
            icon="mdi:rotate-orbit",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="sensor_dirty_left",
            name="Sensor Dirty Left",
            icon="mdi:leak",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="side_brush_left",
            name="Side Brush Left",
            icon="mdi:rotate-360",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
    ],
    Platform.BUTTON: [
        MiioButtonDescription(
            key="virtual_main_brush_work_time",
            name="Reset Main Brush Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_side_brush_work_time",
            name="Reset Side Brush Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_filter_work_time",
            name="Reset Filter Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_sensor_dirty_time",
            name="Reset Sensor Dirty Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
    ],
}


FEATURE_ROCKROBO_VACUUM_V1 = {
    Platform.VACUUM: [
        MiioVacuumDescription(
            key="vacuum",
            name="Vacuum",
            icon="mdi:robot-vacuum",
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="state",
            name="Status",
            icon="mdi:robot-vacuum",
            # device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # native_unit_of_measurement=UnitOfTime.HOURS,
            # state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            # value_scale=3600,
        ),
        MiioSensorDescription(
            key="battery",
            name="Battery Level",
            icon="mdi:battery",
            device_class=SensorDeviceClass.BATTERY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement="%",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="clean_area",
            name="Current Clean Area",
            icon="mdi:texture-box",
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement="m²",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="clean_time",
            name="Current Clean Duration",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            value_scale=60,
        ),
        MiioSensorDescription(
            key="last_clean_start",
            name="Last Clean Start",
            icon="mdi:clock-start",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        MiioSensorDescription(
            key="last_clean_end",
            name="Last Clean End",
            icon="mdi:clock-end",
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        MiioSensorDescription(
            key="last_clean_duration",
            name="Last Clean Duration",
            icon="mdi:timer-outline",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            state_class=SensorStateClass.MEASUREMENT,
            value_scale=60,
        ),
        MiioSensorDescription(
            key="last_clean_area",
            name="Last Clean Area",
            icon="mdi:texture-box",
            entity_category=EntityCategory.DIAGNOSTIC,
            native_unit_of_measurement="m²",
            state_class=SensorStateClass.MEASUREMENT,
        ),
        MiioSensorDescription(
            key="filter_left",
            name="Filter Left",
            icon="mdi:air-filter",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="main_brush_left",
            name="Main Brush Left",
            icon="mdi:rotate-orbit",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="sensor_dirty_left",
            name="Sensor Dirty Left",
            icon="mdi:leak",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
        MiioSensorDescription(
            key="side_brush_left",
            name="Side Brush Left",
            icon="mdi:rotate-360",
            device_class=SensorDeviceClass.DURATION,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.HOURS,
            state_class=SensorStateClass.MEASUREMENT,
            # native_precision=,
            value_scale=3600,
        ),
    ],
    Platform.BUTTON: [
        MiioButtonDescription(
            key="virtual_main_brush_work_time",
            name="Reset Main Brush Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_side_brush_work_time",
            name="Reset Side Brush Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_filter_work_time",
            name="Reset Filter Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
        MiioButtonDescription(
            key="virtual_sensor_dirty_time",
            name="Reset Sensor Dirty Work Time",
            icon="mdi:backup-restore",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="async_reset_vacuum_consumable",
        ),
    ],
}

MODEL_COR_FEATURE_MAP = {
    MODEL_CUCO_PLUG_CP1: FEATURE_CUCO_PLUG_CP1,
    MODEL_CUCO_PLUG_CP2: FEATURE_CUCO_PLUG_CP2,
    MODEL_CUCO_PLUG_CO3D: FEATURE_CUCO_PLUG_CO3D,
    MODEL_CUCO_PLUG_CP5: FEATURE_CUCO_PLUG_CP5,
    MODEL_CUCO_PLUG_CP5D: FEATURE_CUCO_PLUG_CP5D,
    MODEL_IOT_PLUG_JDLS1: FEATURE_IOT_PLUG_JDLS1,
    MODEL_UVFIVE_S_LAMP_SLMAP2: FEATURE_UVFIVE_S_LAMP_SLMAP2,
    MODEL_UVFIVE_STERILISER_TIGER: FEATURE_UVFIVE_STERILISER_TIGER,
    MODEL_HYD_AIRER_ZNLYJ1: FEATURE_HYD_AIRER_ZNLYJ1,
    MODEL_YUNMI_WATERPURI_LX5: FEATURE_YUNMI_WATERPURI_LX5,
    MODEL_YEELINK_BHF_LIGHT_V1: FEATURE_YEELINK_BHF_LIGHT_V1,
    MODEL_YEELINK_LIGHT_PANEL1: FEATURE_YEELINK_LIGHT_PANEL1,
    MODEL_VIOMI_DISHWASHER_M02: FEATURE_VIOMI_DISHWASHER_M02,
    MODEL_MINIJ_WASHER_V20: FEATURE_MINIJ_WASHER_V20,
    MODEL_VIOMI_WASHER_U2: FEATURE_VIOMI_WASHER_U2,
    MODEL_CHUANGMI_PLUG_M1: FEATURE_CHUANGMI_PLUG_M1,
    MODEL_CHUANGMI_PLUG_V3: FEATURE_CHUANGMI_PLUG_V3,
    MODEL_LUMI_GATEWAY_V3: FEATURE_LUMI_GATEWAY_V3,
    MODEL_LUMI_ACPARTNER_V3: FEATURE_LUMI_ACPARTNER_V3,
    MODEL_CHUNMI_JUICER_A1: FEATURE_CHUNMI_JUICER_A1,
    MODEL_CHUNMI_COOKER_K1PRO1: FEATURE_CHUNMI_COOKER_K1PRO1,
    MODEL_DAYANG_MOSQ_QQTQ4: FEATURE_DAYANG_MOSQ_QQTQ4,
    MODEL_ZHIMI_AIR_CONDITIONER_MA1: FEATURE_ZHIMI_AIR_CONDITIONER_MA1,
    MODEL_DMAKER_FAN_P10: FEATURE_DMAKER_FAN_P10,
    MODEL_ROBOROCK_VACUUM_A23: FEATURE_ROBOROCK_VACUUM_A23,
    MODEL_ROCKROBO_VACUUM_V1: FEATURE_ROCKROBO_VACUUM_V1,
}


# Exceptions
class AuthException(Exception):
    """Exception indicating an authentication error."""


class SetupException(Exception):
    """Exception indicating a failure during setup."""



'''
# MIoT device description template
EXAMPLE_MIOT_MODEL = {
    Platform.SWITCH: [
        LanMIoTSwitchDescription(
            name="",
            siid=2,
            piid=1,
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        LanMIoTSensorDescription(
            name="",
            siid=2,
            piid=2,
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENERGY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
    ],
    Platform.NUMBER: [
        LanMIoTNumberDescription(
            name="",
            siid=2,
            piid=5,
            # icon="mdi:power-socket-au",
            # device_class=NumberDeviceClass.
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=0,
            native_max_value=1440,
            native_step=1,
        ),
    ],
    Platform.SELECT: [
        LanMIoTSelectDescription(
            name="",
            siid=2,
            piid=5,
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=[],
        ),
    ],
    Platform.BINARY_SENSOR: [
        LanMIoTBinarySensorDescription(
            name="",
            siid=2,
            piid=5,
            icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.TEXT: [
        LanMIoTTextDescription(
            name="",
            siid=2,
            piid=5,
            icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # mode=,
            # native_min=,
            # native_max=,
            # pattern=,
        ),
    ],
    Platform.LIGHT: [
        LanMIoTLightDescription(
            name="",
            siid=2,
            piid=5,
            icon="mdi:power-socket-au",
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.COVER: [
        LanMIoTCoverDescription(
            name="",
            siid=2,
            piid=5,
            # icon="mdi:power-socket-au",
            device_class=CoverDeviceClass.GARAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # motor_down=,
            # motor_up=,
            # motor_pause=,
        ),
    ],
    NO_SETUP_ENTRY: [
        LanMIoTNoSetupEntryDescription(
            siid=3,
            piid=1,
        )
    ],
}


# miio device description template
EXAMPLE_MIIO_MODEL = {
    Platform.SWITCH: [
        MiioSwitchDescription(
            key="",
            name="",
            icon="mdi:power-socket-au",
            device_class=SwitchDeviceClass.OUTLET,
            # entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.SENSOR: [
        MiioSensorDescription(
            key="",
            name="",
            # icon="mdi:power-socket-au",
            device_class=SensorDeviceClass.ENERGY,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
            state_class=SensorStateClass.TOTAL_INCREASING,
            # native_precision=,
            # options=[],
            # value_scale="",
        ),
    ],
    Platform.NUMBER: [
        MiioNumberDescription(
            key="",
            name="",
            # icon="mdi:power-socket-au",
            # device_class=NumberDeviceClass.
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            native_unit_of_measurement=UnitOfTime.MINUTES,
            native_min_value=0,
            native_max_value=1440,
            native_step=1,
        ),
    ],
    Platform.SELECT: [
        MiioSelectDescription(
            key="",
            name="",
            icon="mdi:menu-open",
            entity_category=EntityCategory.CONFIG,
            # entity_registry_enabled_default=False,
            options=[],
            command="",
        ),
    ],
    Platform.BINARY_SENSOR: [
        MiioBinarySensorDescription(
            key="",
            name="",
            icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.TEXT: [
        MiioTextDescription(
            key="",
            name="",
            icon="mdi:power-socket-au",
            # device_class=,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # mode=,
            # native_min=,
            # native_max=,
            # pattern=,
        ),
    ],
    Platform.LIGHT: [
        MiioLightDescription(
            key="",
            name="",
            icon="mdi:power-socket-au",
            supported_color_modes={ColorMode.COLOR_TEMP},
            default_color_mode=ColorMode.COLOR_TEMP,
            # device_class=,
            # entity_category=,
            # entity_registry_enabled_default=False,
        ),
    ],
    Platform.COVER: [
        MiioCoverDescription(
            key="",
            name="",
            # icon="mdi:power-socket-au",
            device_class=CoverDeviceClass.GARAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            # motor_down=,
            # motor_up=,
            # motor_pause=,
        ),
    ],
    Platform.BUTTON: [
        MiioButtonDescription(
            key="",
            name="",
            icon="",
            # device_class=ButtonDeviceClass.RESTART,
            # entity_category=EntityCategory.DIAGNOSTIC,
            # entity_registry_enabled_default=False,
            method="",
        ),
    ],
    NO_SETUP_ENTRY: [
        key=""
    ],
}
'''