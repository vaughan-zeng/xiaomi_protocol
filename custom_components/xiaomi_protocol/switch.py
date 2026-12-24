"""Support for Xiaomi Protocol device."""
import logging
from collections import defaultdict
from typing import Any, Callable, DefaultDict, List

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.switch import SwitchEntity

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


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.SWITCH
DATA_KEY = "switch.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Switch from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Switch from a config entry."""

    entities: list[SwitchEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedSwitch
    else:
        ClassName = MiioCoordinatedSwitch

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


class LANMIoTCoordinatedSwitch(BaseLANMIoTCoordinatedEntity, SwitchEntity):
    """Representation of Coordinated Xiaomi Protocol Switch."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Xiaomi Protocol Switch."""
        super().__init__(device, entry, unique_id, coordinator, description)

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


class MiioCoordinatedSwitch(BaseMiioCoordinatedEntity, SwitchEntity):
    """Representation of Coordinated Miio Switch."""
    # _group_registry = defaultdict(list)  # class-level registry
    _group_registry: DefaultDict[str, List["MiioCoordinatedSwitch"]] = defaultdict(list)

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Coordinated Miio Switch."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._determine_entity_state()


        # Register mutually exclusive switch group if configured
        self._mutex_group = getattr(description, "mutually_exclusive_group", None)
        if self._mutex_group:
            MiioCoordinatedSwitch._group_registry[self._mutex_group].append(self)

    def _determine_entity_state(self):
        data = self.coordinator.data
        if self._key == "nighttime":
            state = self._extract_value_from_attribute(data, self._key).split("|")[0]
            self._attr_is_on = state == "enable"
        elif self._key.startswith("dishwasher_m02_program_"):
            current_program = self._extract_value_from_attribute(data, "program")
            current_status = self._extract_value_from_attribute(data, "wash_status")
            self._attr_is_on = self._key[-1] == str(current_program) and current_status in [2, 3]
        else:
            raw_value = self._extract_value_from_attribute(data, self._key)
            _LOGGER.debug("entity_id: %s, raw_value: %s, type: %s", self.entity_id, raw_value, type(raw_value))
            # Normalize raw value to boolean
            if isinstance(raw_value, bool):
                self._attr_is_on = raw_value  # Use boolean directly
            elif isinstance(raw_value, str):
                self._attr_is_on = raw_value.strip().lower() == "on"  # Parse string state
            else:
                self._attr_is_on = bool(raw_value)  # Fallback boolean conversion


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()
        self.async_write_ha_state()


    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        if await self._execute_switch_method(self.entity_description.on_method, "Turning on"):
            self._attr_is_on = True

            # Turn off peer switches in the same mutually exclusive group
            if self._mutex_group:
                for entity in MiioCoordinatedSwitch._group_registry[self._mutex_group]:
                    if entity is not self and entity._attr_is_on:
                        # Only update UI state; calling async_turn_off() would stop the active mode too
                        entity._attr_is_on = False
                        entity.async_write_ha_state()

            self.async_write_ha_state()


    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        if await self._execute_switch_method(self.entity_description.off_method, "Turning off"):
            self._attr_is_on = False
            self.async_write_ha_state()


    async def _execute_switch_method(self, method_dict: dict, action_name: str) -> bool:
        """Execute method dict for switch control."""

        # If {'method': <method_name>} is provided, call the custom handler directly
        custom_method = method_dict.get("method")
        if custom_method:
            method = getattr(self, custom_method)
            return await method()

        # Standard command structure: run pre_command first if defined
        pre_command = method_dict.get("pre_command")
        if pre_command:
            success = await self._try_command(
                f"Pre-command for {action_name.lower()} {self.entity_id} failed",
                pre_command,
                self._device
            )
            if not success:
                return False

        # Execute primary command
        command = method_dict.get("command")
        if command:
            return await self._try_command(
                f"{action_name} for {self.entity_id} failed",
                command,
                self._device
            )

        return False  # Fail if neither command nor custom method was configured


    async def _set_child_lock(self, lock_state: int) -> bool:
        """Set child lock state (1=on, 0=off) with power status check."""
        current_status = self._extract_value_from_attribute(self.coordinator.data, "wash_status")
        
        # If device is powered off, try to power it on first
        if current_status == 0:
            power_success = await self._try_command(
                "Turning the dishwasher power on failed.",
                self._device.send, "set_wash_status", [1]
            )
            if not power_success:
                return False
        
        # Set child lock state
        return await self._try_command(
            f"Turning the child lock {'on' if lock_state else 'off'} failed.",
            self._device.send, "set_child_lock", [lock_state]
        )

    async def _child_lock_on(self) -> bool:
        """Turn the child lock on."""
        return await self._set_child_lock(1)

    async def _child_lock_off(self) -> bool:
        """Turn the child lock off."""
        return await self._set_child_lock(0)



    # async def async_on(self) -> bool:
    #     """Turn the switch on."""
    #     return await self._try_command('Turning on failed.',
    #         self._device.on
    #     )

    # async def async_off(self) -> bool:
    #     """Turn the switch off."""
    #     return await self._try_command('Turning off failed.',
    #         self._device.off
    #     )

    # async def async_set_child_lock_on(self) -> bool:
    #     """Turn the child lock on."""
    #     return await self._try_command("Turning the child lock of the miio device on failed.",
    #         self._device.send, "set_child_lock", [1]
    #     )

    # async def async_set_child_lock_off(self) -> bool:
    #     """Turn the child lock off."""
    #     return await self._try_command("Turning the child lock of the miio device off failed.",
    #         self._device.send, "set_child_lock", [0]
    #     )

    # async def async_set_led_on(self):
    #     """Turn the led on."""
    #     return await self._try_command("Turning the led on failed", 
    #         self._device.set_led, True
    #     )

    # async def async_set_led_off(self):
    #     """Turn the led off."""
    #     return await self._try_command("Turning the led off failed", 
    #         self._device.set_led, False
    #     )

    # async def async_set_usb_power_on(self):
    #     """Turn the usb power on."""
    #     return await self._try_command("Turning the usb power on failed", 
    #         self._device.usb_on
    #     )

    # async def async_set_usb_power_off(self):
    #     """Turn the usb power off."""
    #     return await self._try_command("Turning the usb power off failed", 
    #         self._device.usb_off
    #     )

    # async def async_socket_on(self):
    #     """Turn the plug power on."""
    #     return await self._try_command("Turning the plug on failed", 
    #         self._device.ac_v3.socket_on
    #     )

    # async def async_socket_off(self):
    #     """Turn the plug off."""
    #     return await self._try_command("Turning the plug off failed", 
    #         self._device.ac_v3.socket_off
    #     )

