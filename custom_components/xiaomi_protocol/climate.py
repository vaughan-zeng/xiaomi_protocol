"""Support for Xiaomi Protocol climate devices."""
import logging
from miio.airconditioningcompanion import (
    SwingMode,
    FanSpeed,
    OperationMode as MiioOperationModeCode,
    Power as Power_class, 
    Led as Led_class,
)
from enum import Enum
from typing import Any, Dict


from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.const import (
    ATTR_TEMPERATURE,
    ATTR_UNIT_OF_MEASUREMENT,
    CONF_MODEL,
    Platform,
    STATE_OFF,
    STATE_UNKNOWN,
    STATE_UNAVAILABLE,
)
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    HVACMode,
    HVACAction,
    PRESET_NONE,
)

from .const import (
    ATTR_AC_MODEL,
    ATTR_CURRENT_HUMIDITY_ENTITY,
    ATTR_CURRENT_TEMPERATURE_ENTITY,
    ATTR_TEMPERATURE_UNIT,
    ATTR_SWING_ANGLE,
    ATTR_LCD_LEVEL,
    ATTR_VOLUME_STATE,
    MODEL_LUMI_ACPARTNER_V3,
    MODEL_ZHIMI_AIR_CONDITIONER_MA1,
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_COR_FEATURE_MAP,
    ACPartner2HAClimate,
    ZhimiACMode2HAClimate,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .utils import enum_values
from .helpers import generate_miot_unique_id


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.CLIMATE
DATA_KEY = "climate.xiaomi_protocol"

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Climate from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated climate from a config entry."""

    entities: list[ClimateEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedClimate
    else:
        if model in [MODEL_LUMI_ACPARTNER_V3]:
            ClassName = ACPartnerClimate
        elif model in [MODEL_ZHIMI_AIR_CONDITIONER_MA1]:
            ClassName = ZhiMiMiioAirConditioner
        else:
            ClassName = MiioCoordinatedClimate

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


class LANMIoTCoordinatedClimate(BaseLANMIoTCoordinatedEntity, ClimateEntity):
    """Representation of Coordinated Xiaomi Protocol Climate."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Xiaomi Protocol Climate."""


class BaseMiioClimate(BaseMiioCoordinatedEntity, ClimateEntity):
    """Base class for Miio Climate entities with shared initialization logic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize shared climate attributes."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_supported_features = description.supported_features
        self._attr_min_temp:float = description.min_temp
        self._attr_max_temp:float = description.max_temp
        # self._attr_temperature_unit:str = self._unit_of_measurement
        self._attr_temperature_unit:str = description.temperature_unit
        self._attr_target_temperature_step:float = description.target_temperature_step

        # self._attr_fan_modes = list(description.fan_modes)
        self._attr_fan_modes = enum_values(description.fan_modes)
        # self._attr_swing_modes = list(description.swing_modes)
        self._attr_swing_modes = enum_values(description.swing_modes)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Combine base and AC-specific extra state attributes."""
        attrs = {
            **super().extra_state_attributes,
            ATTR_TEMPERATURE_UNIT: self._attr_temperature_unit,
        }
        if hasattr(self, "_get_extra_attrs"):
            attrs.update(self._get_extra_attrs())
        return {k: v for k, v in attrs.items() if v is not None}


    def _is_active(self) -> bool | None:
        """Determine whether the AC is actively running; subclasses must implement."""
        raise NotImplementedError


    def _calculate_hvac_action(self) -> HVACAction | None:
        """Determine current HVAC action from mode and active state."""
        if self._attr_hvac_mode == HVACMode.OFF:
            return HVACAction.OFF

        is_active = self._is_active()
        if is_active is None:
            return HVACAction.IDLE  # Default to idle when active status is unavailable

        match self._attr_hvac_mode:
            case HVACMode.HEAT:
                return HVACAction.HEATING if is_active else HVACAction.IDLE
            case HVACMode.COOL:
                return HVACAction.COOLING if is_active else HVACAction.IDLE
            case HVACMode.DRY:
                return HVACAction.DRYING if is_active else HVACAction.IDLE
            case HVACMode.FAN_ONLY:
                return HVACAction.FAN if is_active else HVACAction.IDLE
            case HVACMode.AUTO:
                if not is_active:
                    return HVACAction.IDLE
                else:
                    return HVACAction.COOLING  # Or infer from temperature delta

                # current_temp = self._attr_current_temperature
                # target_temp = self._attr_target_temperature
                # if current_temp is None or target_temp is None:
                #     return HVACAction.IDLE  # Do not guess without temperature data

                # if current_temp < target_temp - 0.5:
                #     return HVACAction.HEATING
                # elif current_temp> target_temp+ 0.5:
                #     return HVACAction.COOLING
                # else:
                #     return HVACAction.IDLE

            case _:
                return HVACAction.IDLE


class ACPartnerClimate(BaseMiioClimate):
    """Representation of Coordinated Miio AC Partner Climate."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Climate."""
        super().__init__(device, entry, unique_id, coordinator, description)

        # _hvac_modes:list = list(description.hvac_modes)
        _hvac_modes:list = enum_values(description.hvac_modes)
        if self._has_heating:
            _hvac_modes.append(HVACMode.HEAT)
        self._attr_hvac_modes = _hvac_modes

        self._last_on_hvac_mode:HVACMode = None
        self._ac_model:str = None

        self._current_temperature_id:str = self._temp_sensor
        self._current_humidity_id:str = self._humidity_sensor
        _LOGGER.debug(
            "AC Partner external sensors: temp=%s, humidity=%s",
            self._current_temperature_id,
            self._current_humidity_id,
        )

        self._temp_listener_registered = None
        self._humid_listener_registered = None

        self._determine_entity_state()


    async def async_added_to_hass(self) -> None:
        """Register state update listeners with entity validation."""
        await super().async_added_to_hass()

        self._try_setup_sensors()
        # self._determine_entity_state()

    def _try_setup_sensors(self):
        """Register temperature/humidity sensor listeners if available."""
        # Temperature sensor
        if self._current_temperature_id and not self._temp_listener_registered:
            self._setup_temp_listener_if_available()
        
        # Humidity sensor
        if self._current_humidity_id and not self._humid_listener_registered:
            self._setup_humid_listener_if_available()

    def _setup_temp_listener_if_available(self):
        """Register temperature sensor state listener once the sensor is available."""
        if state := self.hass.states.get(self._current_temperature_id):
            # Register listener and keep unsubscribe callback for cleanup
            self._temp_listener_registered = async_track_state_change_event(
                self.hass,
                [self._current_temperature_id],
                self._async_temp_sensor_changed
            )
            self.async_on_remove(self._temp_listener_registered)  # Unsubscribe on entity removal
            self._update_sensor_state(state, is_temperature=True)
            _LOGGER.debug("[Sensor %s] Temperature sensor listener registered", self._current_temperature_id)

    def _setup_humid_listener_if_available(self):
        """Register humidity sensor state listener once the sensor is available."""
        if state := self.hass.states.get(self._current_humidity_id):
            self._humid_listener_registered = async_track_state_change_event(
                self.hass,
                [self._current_humidity_id],
                self._async_humid_sensor_changed
            )
            self.async_on_remove(self._humid_listener_registered)  # Unsubscribe on entity removal
            self._update_sensor_state(state, is_temperature=False)
            _LOGGER.debug("[Sensor %s] Humidity sensor listener registered", self._current_humidity_id)


    @callback
    def _async_temp_sensor_changed(self, event):
        """Handle temperature sensor state changes."""
        new_state = event.data.get("new_state")
        if new_state is None or new_state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
            _LOGGER.debug("[Sensor %s] Ignoring invalid temperature sensor state", self._current_temperature_id)
            return
        
        _LOGGER.debug(
            "[Sensor %s] Temperature sensor update: %s %s", 
            self._current_temperature_id,
            new_state.state,
            new_state.attributes.get(ATTR_UNIT_OF_MEASUREMENT, '')
        )
        self._update_sensor_state(new_state, is_temperature=True)

    @callback
    def _async_humid_sensor_changed(self, event):
        """Handle humidity sensor state changes."""
        new_state = event.data.get("new_state")
        if new_state is None or new_state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
            _LOGGER.debug("[Sensor %s] Ignoring invalid humidity sensor state", self._current_humidity_id)
            return
        
        _LOGGER.debug(
            "[Sensor %s] Humidity sensor update: %s%%", 
            self._current_humidity_id, 
            new_state.state
        )
        self._update_sensor_state(new_state, is_temperature=False)

    def _update_sensor_state(self, state, is_temperature: bool) -> None:
        """Update internal state from sensor values."""
        sensor_id = self._current_temperature_id if is_temperature else self._current_humidity_id
        try:
            value = float(state.state)
        except (ValueError, TypeError):
            _LOGGER.warning("[Sensor %s] Invalid sensor state: %s", sensor_id, state.state)
            return
        
        if is_temperature:
            unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
            self._attr_current_temperature = self.hass.config.units.temperature(value, unit)
            _LOGGER.debug(
                "[Sensor %s] Updated current temperature: %s °C", 
                sensor_id,
                self._attr_current_temperature
            )
        else:
            self._attr_current_humidity = value
            _LOGGER.debug(
                "[Sensor %s] Updated current humidity: %s%%", 
                sensor_id,
                self._attr_current_humidity
            )

        self.async_write_ha_state()


    def _get_extra_attrs(self) -> Dict[str, Any]:
        """Return AC Partner extra state attributes."""
        return {
            ATTR_AC_MODEL: self._ac_model,
            ATTR_CURRENT_TEMPERATURE_ENTITY: self._current_temperature_id,
            ATTR_CURRENT_HUMIDITY_ENTITY: self._current_humidity_id,
        }


    def _determine_entity_state(self):
        '''
        lumi_acpartner_v3 all device_state: {
        'alarm': 'off', 
        'current_program': 1005, 
        'current_progress': 0, 
        'current_volume': 5, 
        'current_status': 'pause', 

        'air_condition_model': b'\x01\x05\x02\x07\x00\x01\x17g\x01', 
        'led': False, 
        'power_socket': 'off', 
        'load_power': 0, 
        'is_on': False, 
        'power': 'off', 
        'mode': <OperationMode.Ventilate: 4>, 
        'fan_speed': <FanSpeed.Auto: 3>, 
        'swing_mode': <SwingMode.Off: '1'>, 
        'target_temperature': 24}
        '''

        data = self.coordinator.data
        air_condition_model = self._extract_value_from_attribute(data, "air_condition_model")
        power = self._extract_value_from_attribute(data, "power")
        hvac_mode_enum = self._extract_value_from_attribute(data, "mode")
        swing_mode_enum = self._extract_value_from_attribute(data, "swing_mode")
        fan_mode_enum = self._extract_value_from_attribute(data, "fan_speed")
        self._attr_target_temperature = self._extract_value_from_attribute(data, "target_temperature")
        self._load_power = float(self._extract_value_from_attribute(data, "load_power"))

        self._ac_model = air_condition_model.hex()
        self._attr_swing_mode = swing_mode_enum.name.lower()
        self._attr_fan_mode = fan_mode_enum.name.lower()

        self._last_on_hvac_mode = ACPartner2HAClimate[hvac_mode_enum.name].value
        if power == STATE_OFF:
            self._attr_hvac_mode = HVACMode.OFF
            self._attr_state = False
        else:
            self._attr_hvac_mode = self._last_on_hvac_mode
            self._attr_state = True

        self._attr_hvac_action = self._calculate_hvac_action()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()


        # Register external sensor listeners the first time they become available
        if not self._temp_listener_registered and self._current_temperature_id:
            self._setup_temp_listener_if_available()
        
        if not self._humid_listener_registered and self._current_humidity_id:
            self._setup_humid_listener_if_available()

        self.async_write_ha_state()


    def _is_active(self) -> bool | None:
        if self._load_power is None:
            return None
        return self._load_power > 50


    @property
    def last_on_hvac_mode(self):
        """Return the last hvac mode when the AC is on (ie heat, cool, fan only)"""
        return self._last_on_hvac_mode


    async def async_set_temperature(self, **kwargs):
        """Set target temperature."""
        if kwargs.get(ATTR_TEMPERATURE) is not None:
            _LOGGER.debug("Setting AC Partner target temperature: %s", kwargs)
            self._attr_target_temperature = kwargs.get(ATTR_TEMPERATURE)

        if await self._send_configuration():
            self._attr_hvac_action = self._calculate_hvac_action()
            self.async_write_ha_state()


    async def async_set_swing_mode(self, swing_mode):
        """Set the swing mode."""
        self._attr_swing_mode = swing_mode
        if await self._send_configuration():
            self.async_write_ha_state()


    async def async_set_fan_mode(self, fan_mode):
        """Set the fan mode."""
        self._attr_fan_mode = fan_mode
        if await self._send_configuration():
            self.async_write_ha_state()


    async def async_set_hvac_mode(self, hvac_mode):
        """Set new target hvac mode."""
        if hvac_mode == HVACMode.OFF:
            success = await self._try_command(
                "Turning the miio device off failed.", self._device.ac_v3.off
            )
            if success:
                self._attr_state = False
                self._attr_hvac_mode = HVACMode.OFF
                if await self._send_configuration():
                    self._attr_hvac_action = HVACAction.OFF
                    self.async_write_ha_state()
        else:
            self._attr_hvac_mode = ACPartner2HAClimate(hvac_mode).value
            self._attr_state = True
            if await self._send_configuration():
                self._attr_hvac_action = self._calculate_hvac_action()
                self.async_write_ha_state()


    async def async_turn_on(self):
        """Turn the AC Partner Climate on."""
        success = await self._try_command(
            "Turning the AC Partner Climate on failed.", self._device.ac_v3.on
        )
        if success:
            self._attr_state = True
            self.async_write_ha_state()


    async def async_turn_off(self):
        """Turn the AC Partner Climate off."""
        success = await self._try_command(
            "Turning the AC Partner Climate off failed.", self._device.ac_v3.off
        )

        if success:
            self._attr_state = False
            # self._attr_hvac_mode = HVACMode.OFF
            self.async_write_ha_state()


    async def _send_configuration(self):
        if self._ac_model is not None:
            led = (self.coordinator.data or {}).get("led")
            if not isinstance(led, bool) or not self.coordinator.last_update_success:
                _LOGGER.warning("Cannot send AC configuration without a current LED state")
                return False
            return await self._try_command(
                "Sending new air conditioner configuration failed.",
                self._device.ac_v3.send_configuration,
                self._ac_model,
                Power_class(int(self._attr_state)),
                (
                    MiioOperationModeCode[ACPartner2HAClimate(self._attr_hvac_mode).name]
                    if self._attr_state
                    else MiioOperationModeCode[ACPartner2HAClimate(self._last_on_hvac_mode).name]
                ),
                int(self._attr_target_temperature),
                FanSpeed[self._attr_fan_mode.title()],
                SwingMode[self._attr_swing_mode.title()],
                Led_class.On if led else Led_class.Off,
            )
        else:
            _LOGGER.error(
                "Model number of the air condition unknown. "
                "Configuration cannot be sent."
            )


class ZhiMiMiioAirConditioner(BaseMiioClimate):
    """Representation of Coordinated Miio Climate."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Climate."""
        super().__init__(device, entry, unique_id, coordinator, description)

        # self._attr_hvac_modes = list(description.hvac_modes)
        # self._attr_preset_modes = list(description.preset_modes)
        self._attr_hvac_modes = enum_values(description.hvac_modes)
        self._attr_preset_modes = enum_values(description.preset_modes)

        # Initialize device-specific attributes
        self._attr_swing_angle: int | None = None
        self._attr_lcd_level: int | None = None
        self._attr_volume_state: str | None = None

        self._determine_entity_state()


    async def async_added_to_hass(self) -> None:
        """Register state update listeners with entity validation."""
        await super().async_added_to_hass()


    def _get_extra_attrs(self) -> Dict[str, Any]:
        """Return ZhiMi AC extra state attributes."""
        return {
            ATTR_SWING_ANGLE: self._attr_swing_angle,
            ATTR_LCD_LEVEL: self._attr_lcd_level,
            ATTR_VOLUME_STATE: self._attr_volume_state,
        }


    def _determine_entity_state(self):
        '''
        model zhimi.aircondition.ma1, Got new status_dict: {
        'open_timer': 0, 
        'lcd_auto': 'off', 
        'ptc_rt': 'off', 
        'vertical_swing': 'off', 
        'speed_level': 3, 
        'power': 'on', 
        'st_temp_dec': 265, 
        'comfort': 'off', 
        'motor_speed': 1100, 
        'idle_timer': 0, 
        'volume': 'on', 
        'he_temp': 41, 
        'ptc': 'off', 
        'ot_run_temp': 28, 
        'silent': 'off', 
        'ep_temp': 23, 
        'vertical_rt': 9, 
        'compressor_frq': 0, 
        'temp_dec': 258, 
        'mode': 'cooling', 
        'vertical_end': 60, 
        'lcd_level': 1, 
        'es_temp': 27
        }
        '''

        data = self.coordinator.data
        power = self._extract_value_from_attribute(data, "power")
        fan_mode = self._extract_value_from_attribute(data, "speed_level")
        hvac_mode = self._extract_value_from_attribute(data, "mode")
        swing_mode = self._extract_value_from_attribute(data, "vertical_swing")
        self._attr_swing_mode = swing_mode
        self._attr_fan_mode = self._attr_fan_modes[fan_mode]
        
        sleep = self._extract_value_from_attribute(data, "silent")
        comfort = self._extract_value_from_attribute(data, "comfort")
        if sleep == "on" and comfort == "on":
            preset_mode = "rest"
        elif sleep == "on":
            preset_mode = "sleep"
        elif comfort == "on":
            preset_mode = "comfort"
        else:
            preset_mode = PRESET_NONE
        self._attr_preset_mode = preset_mode

        self._attr_target_temperature = self._extract_value_from_attribute(data, "st_temp_dec") / 10
        self._attr_is_aux_heat = self._extract_value_from_attribute(data, "ptc_rt")
        self._attr_current_temperature = self._extract_value_from_attribute(data, "temp_dec") / 10

        self._attr_swing_angle = self._extract_value_from_attribute(data, "vertical_rt")
        self._attr_lcd_level = self._extract_value_from_attribute(data, "lcd_level")
        self._attr_volume_state = self._extract_value_from_attribute(data, "volume")
        self._compressor_frq = self._extract_value_from_attribute(data, "compressor_frq")

        _hvac_mode = ZhimiACMode2HAClimate[hvac_mode].value
        if power == STATE_OFF or _hvac_mode == HVACMode.OFF:
            self._attr_hvac_mode = HVACMode.OFF
            self._attr_state = False
        else:
            self._attr_hvac_mode = _hvac_mode
            self._attr_state = True

        self._attr_hvac_action = self._calculate_hvac_action()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()

        self.async_write_ha_state()


    def _is_active(self) -> bool | None:
        if self._compressor_frq is None:
            return None
        return self._compressor_frq > 20


    # def _calculate_hvac_action(self) -> HVACAction | None:
    #     if self._attr_hvac_mode == HVACMode.OFF:
    #         return HVACAction.OFF
            
    #     if self._compressor_frq is None:
    #         return HVACAction.IDLE  # Default to idle without power data

    #     active = self._compressor_frq > 20

    #     match self._attr_hvac_mode:
    #         case HVACMode.HEAT:
    #             return HVACAction.HEATING if active else HVACAction.IDLE

    #         case HVACMode.COOL:
    #             return HVACAction.COOLING if active else HVACAction.IDLE

    #         case HVACMode.DRY:
    #             return HVACAction.DRYING if active else HVACAction.IDLE

    #         case HVACMode.FAN_ONLY:
    #             return HVACAction.FAN if active else HVACAction.IDLE

    #         case HVACMode.AUTO:
    #             if not active:
    #                 return HVACAction.IDLE
    #             else:
    #                 return HVACAction.COOLING

    #         case _:
    #             return HVACAction.IDLE
        

    async def async_set_temperature(self, **kwargs):
        """Set target temperature."""
        if kwargs.get(ATTR_TEMPERATURE) is not None:
            _LOGGER.debug("Setting ZhiMi AC target temperature: %s", kwargs)
            self._attr_target_temperature = kwargs.get(ATTR_TEMPERATURE)

        success = await self._try_command("Set target temperature failed", 
            self._device.send, "set_temperature", int(float(self._attr_target_temperature) * 10)
        )

        if success:
            self._attr_hvac_action = self._calculate_hvac_action()
            self.async_write_ha_state()

    async def async_set_swing_mode(self, swing_mode):
        """Set the swing mode."""
        self._attr_swing_mode = swing_mode
        _LOGGER.debug("Setting ZhiMi AC swing mode: %s", self._attr_swing_mode)

        success = await self._try_command("Set swing mode failed", 
            self._device.send, "set_vertical", self._attr_swing_mode
        )

        if success:
            self.async_write_ha_state()

    async def async_set_fan_mode(self, fan_mode):
        """Set the fan mode."""
        self._attr_fan_mode = fan_mode
        _LOGGER.debug("Setting ZhiMi AC fan mode: %s", self._attr_fan_mode)

        success = await self._try_command("Set fan speed failed", 
            self._device.send, "set_spd_level", [self._attr_fan_modes.index(self._attr_fan_mode)]
        )
        if success:
            self.async_write_ha_state()

    async def async_set_preset_mode(self, preset_mode):
        """Set new target preset mode."""
        self._attr_preset_mode = preset_mode
        if preset_mode == PRESET_NONE:
            result_silent = await self._try_command("Set preset mode failed",
                self._device.send, "set_silent", ["off"]
            )

            result_comfort = await self._try_command("Set preset mode failed",
                self._device.send, "set_comfort", ["off"]
            )

            if result_silent and result_comfort:
                # self._attr_preset_mode = preset_mode
                self.async_write_ha_state()

        elif preset_mode == "sleep":
            result = await self._try_command(
                "Set preset mode failed", self._device.send, "set_silent", ["on"]
            )
            if result:
                # Also turn off comfort mode
                await self._try_command("Set preset mode failed", self._device.send, "set_comfort", ["off"])
                self.async_write_ha_state()

        elif preset_mode == "comfort":
            result = await self._try_command(
                "Set preset mode failed", self._device.send, "set_comfort", ["on"]
            )
            if result:
                # Also turn off silent mode
                await self._try_command("Set preset mode failed", self._device.send, "set_silent", ["off"])
                self.async_write_ha_state()

        elif preset_mode == "rest":
            result_silent = await self._try_command(
                "Set preset mode failed", self._device.send, "set_silent", ["on"]
            )
            result_comfort = await self._try_command(
                "Set preset mode failed", self._device.send, "set_comfort", ["on"]
            )
            if result_silent and result_comfort:
                self.async_write_ha_state()


    async def async_set_hvac_mode(self, hvac_mode):
        """Set new target hvac mode."""
        if hvac_mode == HVACMode.OFF:
            success = await self._try_command(
                "Turning the zhimi AC off failed.", self._device.send, "set_power", ["off"]
            )
            if success:
                self._attr_state = False
                self._attr_hvac_mode = HVACMode.OFF
                self._attr_hvac_action = HVACAction.OFF
                self.async_write_ha_state()
            return

        if not self._attr_state:
            success = await self._try_command(
                "Turning the Zhimi AC on failed.", self._device.send, "set_power", ["on"]
            )
            if not success:
                return

        zhimi_mode = ZhimiACMode2HAClimate(hvac_mode).name
        success = await self._try_command(
            "Set Zhimi AC mode failed.", self._device.send, "set_mode", [zhimi_mode]
        )
        if success:
            self._attr_state = True
            self._attr_hvac_mode = hvac_mode
            self._attr_hvac_action = self._calculate_hvac_action()
            self.async_write_ha_state()


    async def async_turn_on(self):
        """Turn the Zhimi AC on."""
        success = await self._try_command(
            "Turning the Zhimi AC on failed.", self._device.send, "set_power", ["on"]
        )
        if success:
            self._attr_state = True
            self.async_write_ha_state()


    async def async_turn_off(self):
        """Turn the Zhimi AC off."""
        success = await self._try_command(
            "Turning the Zhimi AC off failed.", self._device.send, "set_power", ["off"]
        )

        if success:
            self._attr_state = False
            self._attr_hvac_mode = HVACMode.OFF
            self.async_write_ha_state()



class MiioCoordinatedClimate(BaseMiioClimate):
    """Representation of Coordinated Miio Climate."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Climate."""
        super().__init__(device, entry, unique_id, coordinator, description)