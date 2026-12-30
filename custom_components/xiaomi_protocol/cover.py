"""Support for Xiaomi Protocol device."""
from typing import Any
import logging

from homeassistant.core import HomeAssistant, CALLBACK_TYPE, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.cover import CoverEntity, CoverEntityFeature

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

PLATFORM = Platform.COVER
DATA_KEY = "cover.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Cover from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated cover from a config entry."""

    entities: list[CoverEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedCover
    else:
        ClassName = MiioCoordinatedCover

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


class LANMIoTCoordinatedCover(BaseLANMIoTCoordinatedEntity, CoverEntity):
    """Representation of LAN MIoT Cover Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description, position: int | None = None,):
        """Initialize the LAN MIoT Cover."""
        super().__init__(device, entry, unique_id, coordinator, description)

        # This device supports only discrete motor commands, not a
        # requested position. Report position without advertising a slider.
        self._attr_supported_features = (
            CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP
        )
        self._position = position
        self._set_position: int | None = None
        self._requested_closing = True
        self._unsub_listener_cover: CALLBACK_TYPE | None = None
        self._is_opening = False
        self._is_closing = False
        self._closed = None if position is None else position <= 0

        self.down_value = 2
        self.up_value = 1
        self.pause_value = 0
        self._determine_entity_state()


    @property
    def current_cover_position(self) -> int | None:
        """Return the current position of the cover."""
        return self._position

    @property
    def is_closed(self) -> bool | None:
        """Return if the cover is closed."""
        return self._closed

    @property
    def is_closing(self) -> bool:
        """Return if the cover is closing."""
        return self._is_closing

    @property
    def is_opening(self) -> bool:
        """Return if the cover is opening."""
        return self._is_opening

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the cover."""

        result = await self._try_command(
            f"Close (motor down) the LAN MIoT Cover {self._name} failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":self.down_value}]
        )

        if result:
            self._is_closing = True
            self._is_opening = False
            self._requested_closing = True
            self.async_write_ha_state()

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the cover."""

        result = await self._try_command(
            f"Open (motor up) the LAN MIoT Cover {self._name} failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":self.up_value}]
        )

        if result:
            self._is_opening = True
            self._is_closing = False
            self._requested_closing = False
            self.async_write_ha_state()

    async def async_stop_cover(self, **kwargs: Any) -> None:
        """Stop the cover."""

        result = await self._try_command(
            f"Stop (motor pause) the LAN MIoT Cover {self._name} failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":self.pause_value}]
        )

        if result:
            self._is_closing = False
            self._is_opening = False
            self.async_write_ha_state()

    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        self._determine_entity_state()
        self.async_write_ha_state()

    def _determine_entity_state(self):
        """Interpret the motor position consistently with open/close."""
        cur_pos = self._extract_value_from_attribute(
            self.coordinator.data, "Position"
        )

        status = self._extract_value_from_attribute(
            self.coordinator.data, "Status"
        )

        if cur_pos == 1:
            self._position = 100
            self._closed = False
            self._is_closing = False
            self._is_opening = False
        elif cur_pos == 2:
            self._position = 0
            self._closed = True
            self._is_closing = False
            self._is_opening = False
        elif cur_pos == 0:
            self._position = 50
            self._closed = False
            if status == 0 or status == 3:
                self._is_closing = False
                self._is_opening = False
            elif status == 1:
                self._is_closing = False
                self._is_opening = True
            elif status == 2:
                self._is_closing = True
                self._is_opening = False


class MiioCoordinatedCover(BaseMiioCoordinatedEntity, CoverEntity):
    """Representation of Coordinated Miio Cover."""