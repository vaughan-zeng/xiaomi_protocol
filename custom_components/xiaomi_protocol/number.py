"""Support for Xiaomi Protocol device."""
import logging

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.number import NumberEntity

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

PLATFORM = Platform.NUMBER
DATA_KEY = "number.xiaomi_protocol"

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Number from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Number from a config entry."""

    entities: list[NumberEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedNumber
    else:
        ClassName = MiioCoordinatedNumber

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


class LANMIoTCoordinatedNumber(BaseLANMIoTCoordinatedEntity, NumberEntity):
    """Representation of LAN MIoT Number Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the LAN MIoT Number."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, description.name
        )


    async def async_set_native_value(self, value: float) -> None:
        """Update the current value."""

        result = await self._try_command(
            f"Update the entity {self._name} value failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":value}]
        )

        if result:
            self._attr_native_value = value
            self.async_write_ha_state()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, self.entity_description.name
        )
        self.async_write_ha_state()


class MiioCoordinatedNumber(BaseMiioCoordinatedEntity, NumberEntity):
    """Representation of Miio Number Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio Number."""
        super().__init__(device, entry, unique_id, coordinator, description)

        # self._method = description.method
        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, self._key
        )


    async def async_set_native_value(self, value: float) -> None:
        """Set a value on the miio number entity using a dynamic method template."""
        method_info = self.entity_description.method

        # Execute pre-command if configured
        pre_command = method_info.get("pre_command")
        if pre_command:
            command = pre_command.get("command")
            args = pre_command.get("args", [])
            log_msg = f"Pre-command '{command}' - {args} for {self.entity_id} failed"

            if not await self._try_command(
                log_msg,
                self._device.send,
                command,
                args
            ):
                return

        command = method_info["command"]
        args = method_info["args_template"](value)
        log_msg = f"Setting {self.entity_id} of the {self._device_name} failed"

        success = await self._try_command(
            log_msg,
            self._device.send,
            command,
            args
        )

        if success:
            self._attr_native_value = value
            self.async_write_ha_state()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, self._key
        )
        self.async_write_ha_state()


    # async def async_set_native_value(self, value: float) -> None:
    #     """Set an option of the miio device."""
    #     method = getattr(self, self.entity_description.method)
    #     if await method(int(value)):
    #         self._attr_native_value = value
    #         self.async_write_ha_state()


    # async def async_set_oscillation_angle(self, angle: int) -> bool:
    #     """Set the volume."""
    #     return await self._try_command(
    #         "Setting angle of the miio device failed.", 
    #         self._device.send, "set_swing", ["angle", angle]
    #     )


    # async def async_set_aim_temp(self, value: int) -> bool:
    #     """Set the volume."""
    #     return await self._try_command(
    #         "Setting aim temperature of the miio device failed.", 
    #         self._device.send, "set_temp", [value]
    #     )

