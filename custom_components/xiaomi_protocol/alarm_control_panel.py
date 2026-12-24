"""Support for Xiomi protocol Gateway alarm control panels."""

from __future__ import annotations

import logging

from homeassistant.components.alarm_control_panel import (
    AlarmControlPanelEntity,
    AlarmControlPanelEntityFeature,
    AlarmControlPanelState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)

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

PLATFORM = Platform.ALARM_CONTROL_PANEL
DATA_KEY = "alarm_control_panel.xiaomi_protocol"

XIAOMI_STATE_ARMED_VALUE = "on"
XIAOMI_STATE_DISARMED_VALUE = "off"
XIAOMI_STATE_ARMING_VALUE = "oning"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Gateway Alarm from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated AlarmControlPanel from a config entry."""

    entities: list[AlarmControlPanelEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedAlarmControlPanel
    else:
        ClassName = MiioCoordinatedAlarmControlPanel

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


class LANMIoTCoordinatedAlarmControlPanel(BaseLANMIoTCoordinatedEntity, AlarmControlPanelEntity):
    """Representation of Xiaomi Protocol AlarmControlPanel."""


class MiioCoordinatedAlarmControlPanel(BaseMiioCoordinatedEntity, AlarmControlPanelEntity):
    """Representation of Miio AlarmControlPanel."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio AlarmControlPanel."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_supported_features = description.supported_features
        self._attr_code_arm_required = description.code_arm_required

        self._determine_entity_state()

    def _determine_entity_state(self):
        state = self._extract_value_from_attribute(
            self.coordinator.data, self._key
        )

        _LOGGER.debug("Got new state: %s", state)

        # self._attr_available = True

        if state == XIAOMI_STATE_ARMED_VALUE:
            self._attr_alarm_state = AlarmControlPanelState.ARMED_AWAY
        elif state == XIAOMI_STATE_DISARMED_VALUE:
            self._attr_alarm_state = AlarmControlPanelState.DISARMED
        elif state == XIAOMI_STATE_ARMING_VALUE:
            self._attr_alarm_state = AlarmControlPanelState.ARMING
        else:
            _LOGGER.warning(
                "New state (%s) doesn't match expected values: %s/%s/%s",
                state,
                XIAOMI_STATE_ARMED_VALUE,
                XIAOMI_STATE_DISARMED_VALUE,
                XIAOMI_STATE_ARMING_VALUE,
            )
            self._attr_alarm_state = None

        _LOGGER.debug("State value: %s", self._attr_alarm_state)


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.
        self._determine_entity_state()
        self.async_write_ha_state()


    async def async_alarm_arm_away(self, code: str | None = None) -> None:
        """Turn on."""
        result = await self._try_command(
            "Turning the alarm on failed: %s", self._device.device.send, "set_arming", ["on"]
        )

        if result:
            # Optimistically sync state
            self._attr_alarm_state = AlarmControlPanelState.ARMING

            self.async_write_ha_state()
            _LOGGER.debug("Alarm state updated: %s", self.state)


    async def async_alarm_disarm(self, code: str | None = None) -> None:
        """Turn off."""
        result = await self._try_command(
            "Turning the alarm off failed: %s", self._device.device.send, "set_arming", ["off"]
        )

        if result:
            # Optimistically sync state
            self._attr_alarm_state = AlarmControlPanelState.DISARMED

            self.async_write_ha_state()
            _LOGGER.debug("Alarm state updated: %s", self.state)
