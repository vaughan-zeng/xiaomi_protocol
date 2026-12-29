"""Support for Xiaomi Protocol fan devices."""
import logging
from typing import Any
from math import ceil, floor

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.fan import (
    FanEntity, 
    FanEntityFeature, 
    DIRECTION_FORWARD, 
    DIRECTION_REVERSE
)
from homeassistant.util.percentage import (
    percentage_to_ranged_value,
    ranged_value_to_percentage,
)

from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_YEELINK_BHF_LIGHT_V1,
    MODEL_COR_FEATURE_MAP,
    FanMode,
    YeelinkFanSpeedCode,
    PresetMode,
    DmakerFanPresetModeCode,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .utils import enum_values
from .helpers import generate_miot_unique_id


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.FAN
DATA_KEY = "fan.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Fan from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Fan from a config entry."""

    entities: list[FanEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedFan
    else:
        if model in [MODEL_YEELINK_BHF_LIGHT_V1]:
            ClassName = YeelinkMiioCoordinatedFan
        else:
            ClassName = MiioCoordinatedFan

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


class LANMIoTCoordinatedFan(BaseLANMIoTCoordinatedEntity, FanEntity):
    """Representation of Coordinated Xiaomi Protocol Fan."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Xiaomi Protocol Fan."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self.turn_on_key = description.turn_on_key
        self.turn_off_key = description.turn_off_key
        self._attr_supported_features = description.supported_features
        self._attr_preset_modes = enum_values(description.preset_modes)


    '''
    dmaker.fan.p10, miot, Got new status_dict: {'Sound Enabled': True, 'Child Lock': False, 'Indicator LED': True, 'Oscillation Angle': 60, 'Auto Off Delay': 0, 'Fan': True, 'preset_mode': 1, 'swing_mode': True, 'fan_speed': 80}
    '''

    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        data = self.coordinator.data
        self._attr_is_on = self._extract_value_from_attribute(data, self.entity_description.name)
        # if self._attr_is_on:
        self._attr_percentage = self._extract_value_from_attribute(data, "fan_speed")
        self._attr_preset_mode = PresetMode[DmakerFanPresetModeCode(self._extract_value_from_attribute(data, "preset_mode")).name].value
        # else:
        #     self._attr_percentage = 0
        #     self._attr_preset_mode = None
        # _LOGGER.debug(f"dmaker.fan.p10 id: {self.entity_id}, is_on: {self._attr_is_on}, speed:{self._attr_percentage}, preset: {self._attr_preset_mode}")
        self._attr_oscillating = self._extract_value_from_attribute(data, "swing_mode")

        self.async_write_ha_state()


    @property
    def is_on(self):
        return self._attr_is_on


    async def async_set_direction(self, direction: str) -> None:
        """Set the direction of the fan."""
        if direction == "forward":
            value = 2

        if direction == "reverse":
            value = 1

        swing_mode = self.coordinator.data["swing_mode"]

        if swing_mode:
            _LOGGER.debug("Minij Washer is running. Sending pause command.")
            await self._try_command(
                f"Press button {self._name} failed.",
                self._device.send,
                'set_properties', [{"siid":self._siid, "piid":4, "value":False}]
            )

        await self._try_command(
            "Setting move direction of the miio device failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":9, "value":value}]
        )


    async def async_oscillate(self, oscillating: bool) -> None:
        """Oscillate the fan."""
        success = await self._try_command(
            "Setting move direction of the miio device failed.",
            self._device.send, 'set_properties', [{"siid":self._siid, "piid":4, "value":oscillating}]
        )
        
        if success:
            self._attr_oscillating = oscillating
            self.async_write_ha_state()


    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set the preset mode of the fan."""
        _preset_code = DmakerFanPresetModeCode[PresetMode(preset_mode).name].value

        success = await self._try_command(
            "Setting fan speed of the miio device failed.",
            self._device.send, 'set_properties', [{"siid":self._siid, "piid":3, "value":_preset_code}]
        )
        
        if success:
            self._attr_preset_mode = preset_mode
            self.async_write_ha_state()


    async def async_set_percentage(self, percentage: int) -> None:
        """Set the speed percentage of the fan."""
        success = await self._try_command(
            "Setting fan speed of the miio device failed.",
            self._device.send, 'set_properties', [{"siid":self._siid, "piid":10, "value":percentage}]
        )
        
        if success:
            self._attr_percentage = percentage
            self.async_write_ha_state()


    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn on an option of the miio fan device."""
        _LOGGER.debug(f"Turning on fan {self._name}, percentage={percentage}, preset_mode={preset_mode}")

        result = await self._try_command(
            f"Turning the entity {self._name} on failed.",
            self._device.send,
            'set_properties', [{"siid": self._siid, "piid": self._piid, "value": self.turn_on_key}]
        )

        if result:
            self._attr_is_on = True

            # Apply requested speed percentage or preset mode if provided
            if percentage is not None:
                await self.async_set_percentage(percentage)
            if preset_mode is not None:
                await self.async_set_preset_mode(preset_mode)

            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off an option of the miio device."""
        result = await self._try_command(
            f"Turning the entity {self._name} off failed.",
            self._device.send,
            'set_properties', [{"siid": self._siid, "piid": self._piid, "value": self.turn_off_key}]
        )

        if result:
            self._attr_is_on = False
            self.async_write_ha_state()



class YeelinkMiioCoordinatedFan(BaseMiioCoordinatedEntity, FanEntity):
    """Representation of Yeelink Miio Coordinated Fan."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize Yeelink Miio Coordinated Fan."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_supported_features = description.supported_features
        self._attr_preset_modes = enum_values(description.preset_modes)

        self._fan_mode = self._key

        self._mode_speeds = {
            'drying_cloth': 0,
            'coolwind': 1,
            'drying': 2,
            'venting': 3,
            'warmwind': 4,
        }

        self._determine_entity_state()

    def _determine_entity_state(self):
        '''
        yeelink.bhf_light.v1, miio, Got new status dict: {
            'nighttime': 'disable|220000|060000|0', 
            'ct': 4237, 
            'light_mode': 'daylight', 
            'swing_action': 'angle', 
            'delayoff': 0, 
            'humidity': 73, 
            'bh_mode': 'bh_off', 
            'swing_angle': 0, 
            'temperature': 30, 
            'aim_temp': 44, 
            'bh_delayoff': 0, 
            'bright': 100, 
            'fan_speed_idx': 12112, 
            'nl_br': 81, 
            'power': 'off'
        }
        '''
        data = self.coordinator.data
        bh_mode = self._extract_value_from_attribute(data, "bh_mode")
        _LOGGER.debug("Yeelink bath heater mode: %s", bh_mode)

        self._attr_is_on = bh_mode == self._fan_mode

        self._update_speed_or_preset(data)

        self._attr_oscillating = self._extract_value_from_attribute(data, "swing_action") == 'swing'


    def _update_speed_or_preset(self, data):
        fls = str(self._extract_value_from_attribute(data, "fan_speed_idx"))
        spd = int(fls[self._mode_speeds.get(self._fan_mode, 0)])
        
        if not self._attr_preset_modes:
            self.percen = ranged_value_to_percentage((1, self._attr_speed_count), spd+1)
            self._attr_percentage = self.percen if self._attr_is_on else 0
        else:
            # self._preset_mode = self._reverse_preset_dict.get(spd)
            self._preset_mode = FanMode[YeelinkFanSpeedCode(spd).name].value
            self._attr_preset_mode = self._preset_mode if self._attr_is_on else None


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()

        self.async_write_ha_state()


    async def async_oscillate(self, oscillating: bool) -> None:
        """Oscillate the fan."""
        act = 'swing' if oscillating else 'stop'
        _LOGGER.debug('Setting oscillating for %s: %s(%s)',
                      self._name, act, oscillating)
        # result = await self.async_command('set_swing', [act, 0])
        result = await self._try_command(
            f'Setting oscillating for {self._name}: {act}({oscillating}) failed.',
            self._device.send, 'set_swing', [act, 0])
        if result:
            self._oscillating = oscillating
            self.async_write_ha_state()


    async def async_set_percentage(self, percentage: int) -> None:
        """Set the speed percentage of the fan."""

        if percentage == 0:
            await self.async_turn_off()
            return

        # Calculate speed gear (e.g. speed_count=3 maps to gears 1-3)
        speed_gear = percentage_to_ranged_value((1, self._attr_speed_count), percentage)
        speed_gear = ceil(speed_gear) - 1  # Convert to 0-based index

        await self._async_set_speed_gear(speed_gear, percentage=percentage, context="percentage")


    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set the preset mode of the fan."""

        # if preset_mode not in self._preset_dict:
        #     raise ValueError(f"Invalid preset mode: {preset_mode}")
        
        # speed_gear = int(self._preset_dict[preset_mode])
        speed_gear = YeelinkFanSpeedCode[FanMode(preset_mode).name].value
        _LOGGER.debug(
            "Setting preset mode speed for %s: %s (%s)",
            self._name,
            speed_gear,
            preset_mode,
        )

        await self._async_set_speed_gear(speed_gear, preset=preset_mode, context="preset")


    async def _async_set_speed_gear(
        self, 
        speed_gear: int, 
        percentage: int = None, 
        preset: str = None, 
        context: str = ""
    ) -> None:
        """Core helper to set fan speed gear."""
        _LOGGER.debug("%s speed gear request from %s: %d", self._name, context, speed_gear)
        
        # Special speed gear mapping if required
        if speed_gear == 3:
            speed_gear = 9  # Device-specific speed gear mapping
        
        # Send device control command
        if self._attr_is_on:
            result = await self._try_command(
                "set_gears_idx failed",
                self._device.send, 'set_gears_idx', [speed_gear]
            )
        else:
            # If device is off, power on first before setting speed
            result = await self._async_turn_on_mode()
            if result:
                result = await self._try_command(
                    "set_gears_idx failed",
                    self._device.send, 'set_gears_idx', [speed_gear]
                )

        # Update entity state
        if result:
            if percentage:
                self._attr_percentage = percentage
            if preset:
                self._attr_preset_mode = preset
            self.async_write_ha_state()


    async def _async_turn_on_mode(self) -> None:
        """Turn on the fan."""

        result = await self._try_command(
            "Turning on fan failed", 
            self._device.send, 'set_bh_mode', [self._fan_mode]
        )
        if result:
            self._attr_is_on = True
        
        return result


    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn on the fan."""

        _LOGGER.debug(f"self._name: {self._name}, percentage: {percentage}, preset_mode: {preset_mode}")

        # Prefer preset_mode if provided
        if preset_mode:
            await self.async_set_preset_mode(preset_mode)
        elif percentage is not None:
            await self.async_set_percentage(percentage)
        else:
            # Default power-on behavior
            result = await self._try_command(
                "Turning on fan failed", 
                self._device.send, 'set_bh_mode', [self._fan_mode]
            )
            if result:
                # self._state = True
                self._attr_is_on = True
                self.async_write_ha_state()


    async def async_turn_off(self, **kwargs):
        _LOGGER.debug('Turning off for %s.', self._name)
        result = await self._try_command('Turning off failed.', self._device.send, 'stop_bath_heater')

        if result:
            self._attr_is_on = False
            self._attr_percentage = 0
            self._attr_preset_mode = None
            self.async_write_ha_state()


class MiioCoordinatedFan(BaseMiioCoordinatedEntity, FanEntity):
    """Representation of Coordinated Miio Fan."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Fan."""
        super().__init__(device, entry, unique_id, coordinator, description)