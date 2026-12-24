"""Support for Xiaomi Protocol device."""
import logging

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_MODEL,
    Platform,
)
from homeassistant.components.button import (
    ButtonDeviceClass,
    ButtonEntity,
    ButtonEntityDescription,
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

PLATFORM = Platform.BUTTON
DATA_KEY = "button.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Button from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Button from a config entry."""

    entities: list[ButtonEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedButton
    else:
        ClassName = MiioCoordinatedButton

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


class LANMIoTCoordinatedButton(BaseLANMIoTCoordinatedEntity, ButtonEntity):
    """Representation of LAN MIoT Button Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the LAN MIoT Button."""
        super().__init__(device, entry, unique_id, coordinator, description)
        self._aiid = description.aiid


    async def async_press(self) -> None:
        """Handle the button press."""
        method = getattr(self, self.entity_description.method, None)
        if callable(method):
            await method()
        else:
            await self._try_command(
                f"Press button {self._name} failed.",
                self._device.send, 'action', {"siid":self._siid, "aiid":self._aiid}
            )


    async def async_press_minij_washer_start_pause(self):
        """Toggle start/pause for the minij washing machine."""
        washer_state = self.coordinator.data["Washer State"]
        # ["Off", "Standby", "Run", "Pause", "Fault", "Delay", "EOC", "E6"]

        if washer_state == 2:
            _LOGGER.debug("Minij Washer is running. Sending pause command.")
            await self._try_command(
                f"Minij Washer press the button (siid:{self._siid}, aiid:2) failed.",
                self._device.send, 'action', {"siid":self._siid, "aiid":2}
            )
        elif washer_state == 1 or washer_state == 3:
            _LOGGER.debug(f"Minij Washer state code is {washer_state}. Sending pause command.")
            await self._try_command(
                f"Minij Washer press the button (siid:{self._siid}, aiid:1) failed.",
                self._device.send, 'action', {"siid":self._siid, "aiid":1}
            )
        else:
            _LOGGER.warning(f"Minij Washer state code is {washer_state}. Sending pause command.")


    # async def async_press_dmaker_fan_swing_angle(self):
    #     """Toggle start/pause for the minij washing machine."""
    #     swing_mode = self.coordinator.data["swing_mode"]

    #     if swing_mode:
    #         _LOGGER.debug("Minij Washer is running. Sending pause command.")
    #         await self._try_command(
    #             f"Press button {self._name} failed.",
    #             self._device.send,
    #             'set_properties', [{"siid":self._siid, "piid":4, "value":False}]
    #         )

    #         await self._try_command(
    #             f"Press button {self._name} failed.",
    #             self._device.send,
    #             'set_properties', [{"siid":self._siid, "piid":9, "value":self._aiid}]
    #         )
    #     else:
    #         # _LOGGER.debug(f"Minij Washer state code is {washer_state}. Sending pause command.")
    #         await self._try_command(
    #             f"Press button {self._name} failed.",
    #             self._device.send,
    #             'set_properties', [{"siid":self._siid, "piid":9, "value":self._aiid}]
    #         )


class MiioCoordinatedButton(BaseMiioCoordinatedEntity, ButtonEntity):
    """Representation of Miio Button Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio Button."""
        super().__init__(device, entry, unique_id, coordinator, description)


    async def async_press(self) -> None:
        """Handle the button press."""
        method = getattr(self, self.entity_description.method, None)
        if callable(method):
            await method()
        else:
            _LOGGER.warning("%s: Method %s not found.", self.name, self.entity_description.method)


    async def async_press_viomi_dishwasher_pause_continue(self):
        """Press dishwasher start."""
        wash_status = self.coordinator.data["wash_status"]
        # ["Off", "Idle", "Running", "Paused", "Completed", "Delayed", "Fresh Keep"]

        if wash_status == 3:
            _LOGGER.debug("Dishwasher is paused. Sending resume command.")
            await self._try_command(
                "Failed to resume dishwasher.", 
                self._device.send, "set_wash_status", [2]
            )
        elif wash_status == 2:
            _LOGGER.debug(f"Dishwasher is running. Sending pause command.")
            await self._try_command(
                "Failed to pause dishwasher.", 
                self._device.send, "set_wash_status", [3]
            )
        else:
            _LOGGER.warning(f"Dishwasher status code is {wash_status}. Press pause/continue button.")


    async def async_reset_vacuum_consumable(self):
        """Press reset vacuum consumable."""
        await self._try_command(
            f"Failed to {self.name}.", 
            self._device.send, "reset_consumable", [self._key]
        )