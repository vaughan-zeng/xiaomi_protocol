"""Support for Xiaomi Protocol device."""
import logging

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.binary_sensor import BinarySensorEntity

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

PLATFORM = Platform.BINARY_SENSOR
DATA_KEY = "binary_sensor.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Binary Sensor from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Binary Sensor from a config entry."""

    entities: list[BinarySensorEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedBinarySensor
    else:
        ClassName = MiioCoordinatedBinarySensor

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


class LANMIoTCoordinatedBinarySensor(BaseLANMIoTCoordinatedEntity, BinarySensorEntity):
    """Representation of LAN MIoT Binary Sensor Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Xiaomi Protocol Binary Sensor."""
        super().__init__(device, entry, unique_id, coordinator, description)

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



class MiioCoordinatedBinarySensor(BaseMiioCoordinatedEntity, BinarySensorEntity):
    """Representation of Miio Binary Sensor Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Xiaomi Protocol Binary Sensor."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._update_state()


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        self._update_state()
        self.async_write_ha_state()


    def _update_state(self):
        """Update the internal state from coordinator data."""
        _native_value = self._extract_value_from_attribute(
            self.coordinator.data, self.entity_description.key
        )
        self._attr_is_on = self.entity_description.state_method(_native_value)


    def _extract_value_from_attribute(self, data, key):
        if isinstance(data, dict):
            return data.get(key)
        return getattr(data, key, None)

