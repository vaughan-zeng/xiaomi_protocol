"""Support for Xiaomi Protocol device."""
import logging
from math import ceil, floor
from typing import Any
# from miio import Yeelight, DeviceException

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import color as color_util
from miio.utils import brightness_and_color_to_int
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.light import (
    LightEntity, 
    # SUPPORT_BRIGHTNESS, 
    # SUPPORT_COLOR_TEMP, 
    # SUPPORT_COLOR,
    # ATTR_COLOR_TEMP,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_BRIGHTNESS,
    ATTR_RGB_COLOR,
    ATTR_HS_COLOR,
    ColorMode,
)

from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_COR_FEATURE_MAP,
    YEELIGHT_DEFAULT_MAX_KELVIN,
    YEELIGHT_DEFAULT_MIN_KELVIN,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .helpers import generate_miot_unique_id


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.LIGHT
DATA_KEY = "light.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Light from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Light from a config entry."""

    entities: list[LightEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    # if model.startswith("yeelink."):
    #     device = Yeelight(ip=config_entry.data[CONF_HOST], token=config_entry.data[CONF_TOKEN])
    # else:
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedLight
    else:
        if model in ["lumi.gateway.v3"]:
            ClassName = MiioGatewayCoordinatedLight
        elif model.startswith("yeelink."):
            ClassName = YeelightMiioCoordinatedLight
        # else:
        #     ClassName = MiioCoordinatedLight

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


class LANMIoTCoordinatedLight(BaseLANMIoTCoordinatedEntity, LightEntity):
    """Representation of LAN MIoT Light Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the LAN MIoT Light."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_supported_color_modes = description.supported_color_modes
        self._attr_color_mode = description.default_color_mode

        # Supported color modes configuration
        self.turn_on_key = description.turn_on_key
        self.turn_off_key = description.turn_off_key

        self._attr_is_on = self._extract_value_from_attribute(
            self.coordinator.data, description.name
        )


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._attr_is_on = self._extract_value_from_attribute(
            self.coordinator.data, self.entity_description.name
        )
        self.async_write_ha_state()


class YeelightMiioCoordinatedLight(BaseMiioCoordinatedEntity, LightEntity):
    """Representation of Miio Light Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio Light."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_supported_color_modes = description.supported_color_modes
        self._attr_color_mode = description.default_color_mode

        self._attr_min_color_temp_kelvin = YEELIGHT_DEFAULT_MIN_KELVIN
        self._attr_max_color_temp_kelvin = YEELIGHT_DEFAULT_MAX_KELVIN

        # Device protocol command and property mapping
        self._device_map = {
            "yeelink.bhf_light.v1": {
                "Main Light": ["on", ("set_power", ["on","smooth",500,1])],
                "Night Light": ["on", ("set_power", ["on","smooth",500,5])],
                "mode_name": "light_mode",
                "mode_code": {"Main Light": "daylight", "Night Light": "nightlight"},
                "brightness_code": {"Main Light": "bright", "Night Light": "nl_br"}
            },
            "yeelink.light.panel1": {
                "Main Light": [("set_power", ["on","smooth",500,1])],
                "Night Light": [("set_power", ["on","smooth",500,5])],
                "mode_name": "active_mode",
                "mode_code": {"Main Light": "0", "Night Light": "1"},
                "brightness_code": {"Main Light": "bright", "Night Light": "nl_br"}
            }
        }

        # Look up device property map
        prop_map = self._device_map.get(self._model)
        if prop_map is None:
            _LOGGER.error("Device mode %s is not setting prop map, skip initialization", self._model)
            self.on_commands = []
            self.mode_name = None
            self.mode_code = None
            self.brightness_code = None
            return

        self.on_commands = prop_map.get(self.entity_description.name, [])
        self.mode_name = prop_map.get("mode_name")
        self.mode_code = prop_map.get("mode_code", {})[self.entity_description.name]
        self.brightness_code = prop_map.get("brightness_code", {})[self.entity_description.name]

        self.ct_key = "ct"

        self._determine_entity_state()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()

        self.async_write_ha_state()


    def _determine_entity_state(self):
        data = self.coordinator.data
        light_state = self._extract_value_from_attribute(data, self._key) == 'on'
        mode_state = self._extract_value_from_attribute(data, self.mode_name) == self.mode_code
        self._attr_is_on = light_state & mode_state

        bright = self._extract_value_from_attribute(data, self.brightness_code)
        self._attr_brightness = round(255 / 100 * int(bright))

        # if self.supported_features & SUPPORT_COLOR_TEMP:
        self.ct = self._extract_value_from_attribute(data, self.ct_key)
        # self._attr_color_temp_kelvin = self.translate_mired(int(self.ct))
        self._attr_color_temp_kelvin = int(self.ct)


    async def async_turn_on(self, **kwargs):
        _LOGGER.debug('Executing async_turn_on: %s', kwargs)
        needs_update = False

        if not self._attr_is_on:
            # Execute power-on command sequence
            result = await self._execute_commands(self.on_commands)
            if result:
                # Optimistic state sync
                self._attr_is_on = True
                needs_update = True
                # self.coordinator.data[self.mode_name] = self.mode_code

        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            ct_kelvin = kwargs[ATTR_COLOR_TEMP_KELVIN]
            result = await self._try_command(
                'Setting color temperature failed', self._device.set_color_temp, ct_kelvin,
            )
            _LOGGER.debug('Setting %s color temperature to: %s', self.entity_id, ct_kelvin)
            if result:
                self._attr_color_temp_kelvin = ct_kelvin
                needs_update = True

        if ATTR_BRIGHTNESS in kwargs:
            brightness = kwargs[ATTR_BRIGHTNESS]
            percent = round(100 * brightness / 255)
            result = await self._try_command(
                'Setting brightness failed', self._device.set_brightness, percent,
            )
            _LOGGER.debug('Setting %s brightness. brightness: %s, percent: %s.', self.entity_id, brightness, percent)
            if result:
                self._attr_brightness = brightness
                needs_update = True
    
        if needs_update:
            # Single idempotent state write
            self.async_write_ha_state()


    async def _execute_commands(self, command_list):
        """Execute a sequence of device commands."""
        results = []
        for cmd in command_list:
            if isinstance(cmd, tuple):
                method, params = cmd
                results.append(
                    await self._try_command(
                        f"Failed to execute {method}",
                        getattr(self._device, "send"),
                        method,
                        params,
                    )
                )
            else:
                results.append(
                    await self._try_command(
                        f"Failed to execute {cmd}",
                        getattr(self._device, cmd),
                    )
                )
        return all(results)


class MiioGatewayCoordinatedLight(BaseMiioCoordinatedEntity, LightEntity):
    """Representation of a gateway device's light."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio Light."""
        super().__init__(device, entry, unique_id, coordinator, description)
        
        # Use modern supported_color_modes instead of legacy supported_features
        # self._attr_supported_features = description.supported_features
        self._attr_supported_color_modes = description.supported_color_modes
        self._attr_color_mode = description.default_color_mode

        self._is_on = None
        self._brightness_pct = 100
        self._rgb = (255, 255, 255)
        self._hs = (0, 0)

        self._determine_entity_state()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()

        self.async_write_ha_state()


    def _determine_entity_state(self):
        # {'is_on': True, 'brightness': 90, 'rgb': (255, 255, 255)}
        data = self.coordinator.data
        self._attr_is_on = self._extract_value_from_attribute(data, self._key)

        # The gateway uses a combined RGB/brightness command. Keep both
        # components synchronized even when the light is off. Brightness 0
        # means off, not a new selected brightness for the next turn-on.
        brightness_pct = self._extract_value_from_attribute(data, 'brightness')
        if brightness_pct > 0:
            self._brightness_pct = brightness_pct
        self._rgb = tuple(self._extract_value_from_attribute(data, 'rgb'))
        self._attr_brightness = round(255 * self._brightness_pct / 100)
        self._attr_hs_color = color_util.color_RGB_to_hs(*self._rgb)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the light on."""

        # Initialize update flags and parameters
        needs_update = False
        params = {'brightness_pct': None, 'rgb': None}

        # Prepare base parameters (combining power-on and attribute updates)
        current_pct = self._brightness_pct
        current_rgb = self._rgb

        # Process brightness parameter (percentage calculation)
        if ATTR_BRIGHTNESS in kwargs:
            brightness = kwargs[ATTR_BRIGHTNESS]
            exact_pct = round(brightness * 100 / 255, 1)
            params['brightness_pct'] = max(1, min(round(exact_pct), 100))  # Round to nearest integer
            _LOGGER.debug("Processing brightness: %s → %s%%", brightness, params['brightness_pct'])
            needs_update = True

        # Process color parameter (HS to RGB conversion)
        if ATTR_HS_COLOR in kwargs:
            params['rgb'] = color_util.color_hs_to_RGB(*kwargs[ATTR_HS_COLOR])
            _LOGGER.debug('Processing color: RGB%s', params['rgb'])
            needs_update = True

        # Return early if already on and no attributes need updating
        if not needs_update and self._attr_is_on:
            return

        # Merge parameters (new value > current value > default)
        final_pct = params['brightness_pct'] or current_pct or self._brightness_pct
        final_rgb = params['rgb'] or current_rgb or self._rgb

        # Build device payload
        payload = brightness_and_color_to_int(final_pct, final_rgb)
        
        # Send combined command to device
        result = await self._try_command(
            'Device control failed', self._device.device.send, "set_rgb", [payload])

        if result:
            # Atomic state update
            self._attr_is_on = True
            
            self._brightness_pct = final_pct
            self._attr_brightness = int(round(final_pct * 255 / 100))  # Reverse percentage conversion
            self._rgb = final_rgb
            self._attr_hs_color = color_util.color_RGB_to_hs(*final_rgb)

            # Single state write
            self.async_write_ha_state()
            _LOGGER.debug(
                "Gateway light state updated: brightness=%s%%, rgb=%s",
                self._brightness_pct,
                self._rgb,
            )


    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the light off."""
        brightness_and_color = brightness_and_color_to_int(0, self._rgb)

        result = await self._try_command('Turning off failed.',  
            self._device.device.send, "set_rgb", [brightness_and_color])

        if result:
            self._attr_is_on = False
            self.async_write_ha_state()

