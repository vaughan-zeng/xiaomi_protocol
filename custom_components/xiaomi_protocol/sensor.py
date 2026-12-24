"""Support for Xiaomi Protocol sensor devices."""
import logging
import re
from enum import IntEnum
# from datetime import time, datetime as dt

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.util import dt as dt_util
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass

from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_COR_FEATURE_MAP,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .helpers import generate_miot_unique_id


# from datetime import timedelta
# SCAN_INTERVAL = timedelta(seconds=5)

_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.SENSOR
DATA_KEY = "sensor.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol sensor from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated sensor from a config entry."""

    entities: list[SensorEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedSensor
    else:
        ClassName = MiioCoordinatedSensor

    for description in device_all_features:

        if is_miot:
            # entity_unique_id = f"{device_unique_id}_siid{description.siid}_piid{description.piid}"
            entity_unique_id = generate_miot_unique_id(device_unique_id, description)

        else:
            entity_unique_id = f"{device_unique_id}_{description.key}"

        entities.append(
            ClassName(device, config_entry, entity_unique_id, coordinator, description)
        )

    async_add_entities(entities)


class NativeValueProcessor:
    """Mixin class providing sensor value processing capabilities."""

    def _init_common(self, description):
        self._value_scale = description.value_scale
        self._method = getattr(self, description.method) if description.method else None

        self._attr_native_value = self._determine_native_value()

        _LOGGER.debug("Initialized sensor %s with value: %s", self.entity_id, self._attr_native_value)


    def _determine_native_value(self):
        """Determine native value."""
        raw_value = self._extract_value_from_attribute(self.coordinator.data, self._key)

        if raw_value is None:
            _LOGGER.debug("Received None value for %s", self.entity_id)
            return None

        return self._process_sensor_value(raw_value)


    def _process_sensor_value(self, raw_value):
        """Process raw sensor value with multiple handling strategies."""
        try:
            if self._method:
                _LOGGER.debug("Applying sensor processor %s to raw_value: %s", self._method, raw_value)
                return self._method(raw_value)

            else:
                if self.device_class == SensorDeviceClass.TIMESTAMP:
                    try:
                        # Convert numeric timestamp to UTC datetime
                        return dt_util.utc_from_timestamp(float(raw_value)) if raw_value else None
                    except (TypeError, ValueError):
                        return None


                # Value scaling handling
                if self._value_scale:
                    return self._handle_scaled_value(raw_value)
                
                # Option mapping handling
                if self.entity_description.options:
                    return self._handle_option_mapping(raw_value)
                
                # Default case
                return self._apply_unit_precision(raw_value)

        except (TypeError, ValueError, IndexError) as e:
            _LOGGER.error("Error processing value %s for %s: %s",
                raw_value, self.entity_id, str(e)
            )
            return None


    def _handle_scaled_value(self, raw_value):
        """Handle scaled values with type checking."""
        try:
            scaled = float(raw_value) / self._value_scale
            return self._apply_unit_precision(scaled)
        except (TypeError, ValueError) as e:
            _LOGGER.error("Invalid scaling value %s for %s: %s",
                raw_value, self.entity_id, str(e)
            )
            return None

    def _handle_option_mapping(self, raw_value):
        """Handle option mappings with error handling."""
        options = self.entity_description.orig_options or []
        try:
            # Try index-based mapping
            if self.entity_description.orig_options:
                index = options.index(raw_value)
                return self.entity_description.options[index]
            
            # Try direct value mapping
            if isinstance(raw_value, int) and 0 <= raw_value < len(self.entity_description.options):
                return self.entity_description.options[raw_value]
                
            raise ValueError("Invalid option index: {}".format(raw_value))
            
        except (ValueError, IndexError) as e:
            _LOGGER.error("Invalid option mapping for %s: %s -> %s",
                self.entity_id, raw_value, str(e)
            )
            return raw_value

    def _apply_unit_precision(self, value):
        """Apply rounding based on unit of measurement."""
        if value is None or not isinstance(value, (int, float)):
            return value
            
        unit = self.entity_description.native_unit_of_measurement
        precision = 1 if unit in ["V", "W"] else 3 if unit == "A" else None
        
        if precision is not None:
            try:
                return round(float(value), precision)
            except (TypeError, ValueError) as e:
                _LOGGER.error("Rounding failed for %s value %s: %s",
                    self.entity_id, value, str(e)
                )
                return value
        return value


    def _decode_chunmi_program_data(self, hex_str: str) -> str:
        """Decode Chunmi rice cooker program hex string into menu_id_mode_id_name."""
        _LOGGER.debug("Decoding Chunmi program data: %s", hex_str)
        try:
            # 1. Extract menu ID (1 byte)
            menu_id = int(hex_str[0:2], 16)
            
            # 2. Extract mode ID (4-byte big-endian)
            mode_hex = hex_str[2:10]  # Chars 2..9 (4 bytes)
            mode_id = int(mode_hex, 16)
            
            # 3. Extract GBK-encoded program name before trailing 00 terminator
            name_part = hex_str[10:]

            # Only strip a trailing "00" byte to avoid truncating embedded 00 pairs
            if name_part.endswith("00"):
                chinese_hex = name_part[:-2]  # Strip trailing 00
            else:
                chinese_hex = name_part

            # Decode GBK bytes
            chinese_bytes = bytes.fromhex(chinese_hex)
            chinese = chinese_bytes.decode('gbk', errors='replace')
            
            return f"{menu_id}_{mode_id}_{chinese}"
        
        except (ValueError, UnicodeDecodeError) as e:
            _LOGGER.error("Failed to decode Chunmi program data: %s", e)
            return "解析失败"


    def _decode_chunmi_status(self, status_id: int, status_enum: IntEnum) -> str:
        """Decode Chunmi device status ID using the given status enum."""
        try:
            status_name = status_enum(status_id).name
            return status_name
        except ValueError:
            _LOGGER.warning("Unknown status ID %s not in %s", status_id, status_enum.__name__)
            return f"{status_id}_未记录状态"

    def _decode_chunmi_juicer_status_id(self, status_id: int) -> str:
        from .chunmi import JuicerStatusID
        return self._decode_chunmi_status(status_id, JuicerStatusID)


    def _decode_chunmi_cooker_status_id(self, status_id: int) -> str:
        from .chunmi import CookerStatusID
        return self._decode_chunmi_status(status_id, CookerStatusID)


    def _decode_rice_id(self, hex_str: str) -> str:
        """Decode rice ID hex string into rice type name."""
        _LOGGER.debug("Decoding Chunmi rice ID: %s", hex_str)
        from .chunmi import RiceID
        try:
            rice_id = int(hex_str, 16)
        except ValueError as e:
            _LOGGER.error(f"_decode_rice_id. Failed to convert hex string to integer: {str(e)}")
            return "解析失败"
        
        try:
            rice_name = RiceID(rice_id).name
            return rice_name
        except ValueError:
            return f"{rice_id}_未记录米种"

    def _decode_chunmi_favorite_modes(self, mode_ids: str) -> list:
        """Decode favorite recipe ID list."""
        _LOGGER.debug("Decoding Chunmi favorite mode IDs: %s", mode_ids)
        from .chunmi import CookModeID

        mode_id_list = re.findall(r'\w{8}', mode_ids)
        while '00000000' in mode_id_list:
            mode_id_list.remove('00000000')
        names = []
        for mode_id in mode_id_list:
            try:
                name = CookModeID(int(mode_id, 16)).name
            except (ValueError, KeyError):
                name = f"{str(int(mode_id, 16))}_未记录模式"
            names.append(name)
        return names


    def _dishwasher_m02_error_status(self, status_code: int) -> list[str]:
        """Parse dishwasher error codes into human-friendly messages.
        
        Args:
            status_code: Raw error code (bitmask).
        
        Returns:
            List of error descriptions (empty if no errors).
        """
        ERROR_MAPPING = {
            0: "Water leak",          # 1 << 0 = 1
            2: "Low water flow",      # 1 << 2 = 4
            3: "Connection failure",    # 1 << 3 = 8 (InternalConnectionError)
            5: "Temp sensor fault",   # 1 << 5 = 32
            9: "Salt depleted",            # 1 << 9 = 512
            11: "Heater failure",        # 1 << 11 = 2048
        }
        
        return [
            msg for bit, msg in ERROR_MAPPING.items() 
            if status_code & (1 << bit)
        ]


class LANMIoTCoordinatedSensor(BaseLANMIoTCoordinatedEntity, SensorEntity, NativeValueProcessor):
    """Representation of Xiaomi Protocol Sensor Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Xiaomi Protocol Sensor."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._key = description.name

        self._init_common(description)

    @callback
    def _handle_coordinator_update(self):
        """Handle updated data from the coordinator."""
        _LOGGER.debug("Updating sensor: %s", self.entity_id)
        if not self.coordinator.data:
            return

        self._attr_native_value = self._determine_native_value()
        # Sometimes (quite rarely) the device returns None as the sensor value so we
        # check that the value is not None before updating the state.
        if self._attr_native_value is not None:
            self.async_write_ha_state()


class MiioCoordinatedSensor(BaseMiioCoordinatedEntity, SensorEntity, NativeValueProcessor):
    """Representation of Xiaomi Protocol Sensor Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Xiaomi Protocol Sensor."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._init_common(description)

    @callback
    def _handle_coordinator_update(self):
        """Handle updated data from the coordinator."""
        _LOGGER.debug("Updating sensor: %s", self.entity_id)
        if not self.coordinator.data:
            return

        self._attr_native_value = self._determine_native_value()
        # Sometimes (quite rarely) the device returns None as the sensor value so we
        # check that the value is not None before updating the state.
        if self._attr_native_value is not None:
            self.async_write_ha_state()
