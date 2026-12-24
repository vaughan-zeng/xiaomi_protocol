"""Support for Xiaomi Protocol device."""
import logging

# from miio import Device, DeviceException

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.text import TextEntity, TextMode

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

PLATFORM = Platform.TEXT
DATA_KEY = "TEXT.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Text from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Text from a config entry."""

    entities: list[TextEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedText
    else:
        ClassName = MiioCoordinatedText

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


class LANMIoTCoordinatedText(BaseLANMIoTCoordinatedEntity, TextEntity):
    """Representation of LAN MIoT Text Generic."""

    def __init__(self, device, entry, unique_id, device_info_dic, description):
        """Initialize the LAN MIoT Text."""
        super().__init__(device, entry, unique_id, device_info_dic, description)

        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, description.name
        )


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._attr_native_value = self._extract_value_from_attribute(
            self.coordinator.data, self.entity_description.name
        )
        self.async_write_ha_state()

    async def async_set_value(self, value: str) -> None:
        """Update the value."""

        result = await self._try_command(
            f"Update the entity {self._name} text failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":value}]
        )

        if result:
            self._attr_native_value = value
            self.async_write_ha_state()



class MiioCoordinatedText(BaseMiioCoordinatedEntity, TextEntity):
    """Representation of Coordinated Miio Text."""