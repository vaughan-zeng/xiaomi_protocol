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
from homeassistant.components.select import SelectEntity  # type: ignore[import]

from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODELS,
    PROTOCOL,
    MODEL_COR_FEATURE_MAP,
    MODEL_YEELINK_BHF_LIGHT_V1,
)
from .device import (
    BaseLANMIoTCoordinatedEntity,
    BaseMiioCoordinatedEntity,
)
from .helpers import generate_miot_unique_id


_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.SELECT
DATA_KEY = "select.xiaomi_protocol"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol Select from a config entry."""

    await async_setup_coordinated_entry(hass, config_entry, async_add_entities)


async def async_setup_coordinated_entry(hass, config_entry, async_add_entities):
    """Set up the Xiaomi Protocol coordinated Select from a config entry."""

    entities: list[SelectEntity] = []
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    device_all_features = MODEL_COR_FEATURE_MAP[model][PLATFORM]

    is_miot = MODELS[model][PROTOCOL] == "miot"
    if is_miot:
        ClassName = LANMIoTCoordinatedSelect
    else:
        ClassName = MiioCoordinatedSelect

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


class BaseSelectMixin:
    """Provide shared logic for Select entities."""

    def _has_value_mapping(self) -> bool:
        return bool(getattr(self.entity_description, "value_mapping", None))

    def _build_options_list(self):
        if self._has_value_mapping():
            return list(self.entity_description.value_mapping.values())
        return self.entity_description.options or []

    def _determine_current_option(self, key_name):
        try:
            value = self._extract_value_from_attribute(
                self.coordinator.data, key_name
            )
            if self._has_value_mapping():
                return self.entity_description.value_mapping.get(value)
            return self.entity_description.options[value] if self.entity_description.options else None
        except Exception as e:
            _LOGGER.debug("Failed to determine current option: %s", e)
            return None

    def _get_command_value(self, option: str):
        if self._has_value_mapping():
            reverse_map = {
                v: k for k, v in self.entity_description.value_mapping.items()
            }
            return reverse_map[option]
        return self.entity_description.options.index(option)


class LANMIoTCoordinatedSelect(BaseLANMIoTCoordinatedEntity, SelectEntity, BaseSelectMixin):
    """Representation of LAN MIoT Select Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the LAN MIoT Select."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_options = self._build_options_list()
        self._attr_current_option = self._determine_current_option(self.entity_description.name)


    # def _build_options_list(self):
    #     """Build options list for UI display."""
    #     if self.entity_description.value_mapping is not None:
    #     # if hasattr(self.entity_description, "value_mapping"):
    #         return list(self.entity_description.value_mapping.values())
    #     return self.entity_description.options


    # def _determine_current_option(self):
    #     """Determine the current option based on coordinator data."""
    #     try:
    #         value = self._extract_value_from_attribute(
    #             self.coordinator.data, self.entity_description.name
    #         )

    #         if self.entity_description.value_mapping is not None:
    #         # if hasattr(self.entity_description, "value_mapping"):
    #             return self.entity_description.value_mapping.get(value)

    #         # Fallback to index-based
    #         return self.entity_description.options[value]

    #     except Exception as e:
    #         _LOGGER.debug("Failed to determine current option: %s", e)
    #         return None


    async def async_select_option(self, option: str) -> None:
        """Update the current selected option."""
        try:
            # value_mapping takes precedence
            # if self.entity_description.value_mapping is not None:
            # # if hasattr(self.entity_description, "value_mapping"):
            #     reverse_map = {
            #         v: k for k, v in self.entity_description.value_mapping.items()
            #     }
            #     value = reverse_map[option]
            # else:
                # Fall back to option index
            #     value = self.entity_description.options.index(option)

            value = self._get_command_value(option)

            result = await self._try_command(
                f"Update the LAN MIoT Select {self._name} option failed.",
                self._device.send,
                "set_properties",
                [{"siid": self._siid, "piid": self._piid, "value": value}],
            )

            if result:
                self._attr_current_option = option
                self.async_write_ha_state()

        except Exception as e:
            _LOGGER.warning("Failed to select option '%s': %s", option, e)


    @callback
    def _handle_coordinator_update(self):
        """Handle updated data from the coordinator."""
        option = self._determine_current_option(self.entity_description.name)
        if option is not None:
            self._attr_current_option = option
            self.async_write_ha_state()


class MiioCoordinatedSelect(BaseMiioCoordinatedEntity, SelectEntity, BaseSelectMixin):
    """Representation of Miio Select Generic."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the Miio Select."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._attr_options = self._build_options_list()
        self._attr_current_option = self._determine_current_option(self.entity_description.key)


    # def _build_options_list(self):
    #     """Build options list for UI display."""
    #     if self.entity_description.value_mapping is not None:
    #     # if hasattr(self.entity_description, "value_mapping"):
    #         return list(self.entity_description.value_mapping.values())
    #     return self.entity_description.options


    # def _determine_current_option(self):
    #     """Determine the current option based on coordinator data."""
    #     try:
    #         value = self._extract_value_from_attribute(
    #             self.coordinator.data, self.entity_description.name
    #         )

    #         if self.entity_description.value_mapping is not None:
    #         # if hasattr(self.entity_description, "value_mapping"):
    #             return self.entity_description.value_mapping.get(value)

    #         # Fallback to index-based
    #         return self.entity_description.options[value]

    #     except Exception as e:
    #         _LOGGER.debug("Failed to determine current option: %s", e)
    #         return None


    async def async_select_option(self, option: str) -> None:
        """Set a value on the miio number entity using a dynamic method template."""

        command = self.entity_description.command
        if not command:
            _LOGGER.warning(f"Miio Select entity {self._name} select command is None, Failed to select option {option}.")
            return
        try:
            # value_mapping takes precedence
            # if self.entity_description.value_mapping is not None:
            #     reverse_map = {
            #         v: k for k, v in self.entity_description.value_mapping.items()
            #     }
            #     args = reverse_map[option]
            # else:
                # Fall back to option index
            #     args = self.entity_description.options.index(option)

            args = self._get_command_value(option)

            success = await self._try_command(
                f"Setting {self.entity_id} of the {self._device_name} failed",
                self._device.send,
                command,
                args
            )

            if success:
                self._attr_current_option = option
                self.async_write_ha_state()

        except Exception as e:
            _LOGGER.warning("Failed to set option '%s': %s", option, e)


    @callback
    def _handle_coordinator_update(self):
        """Fetch state from the device."""
        # On state change the device doesn't provide the new state immediately.

        option = self._determine_current_option(self.entity_description.key)
        if option is not None:
            self._attr_current_option = option
            self.async_write_ha_state()

