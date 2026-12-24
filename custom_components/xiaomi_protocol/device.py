"""Code to handle a Xiaomi Protocol Device."""
from functools import partial
# from datetime import timedelta, datetime
import datetime
from enum import Enum
import logging
from typing import Any, TypeVar

from construct.core import ChecksumError
from miio import Device, DeviceException


# from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.entity import DeviceInfo, Entity
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.const import (
    CONF_MODEL,
    CONF_MAC,
    ATTR_CONNECTIONS,
    ATTR_MODEL,
    ATTR_MANUFACTURER,
    ATTR_SW_VERSION,
    ATTR_HW_VERSION
)

from .const import (
    CONF_USE_DEFAULT_NAME_FLAG,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    CONF_HEATING_MODE,
    DOMAIN,
    SUCCESS,
    MIOT_SET_SUCCESS,
    AuthException, 
    SetupException,
    DEFAULT_ACRONYMS,
    )


_LOGGER = logging.getLogger(__name__)

_T = TypeVar("_T", bound=DataUpdateCoordinator[Any])


def smart_title(name: str, acronyms: set[str] = DEFAULT_ACRONYMS) -> str:
    """Capitalize each word but preserve acronyms."""
    words = name.split()
    return " ".join(
        word.upper() if word.upper() in acronyms else word.capitalize()
        for word in words
    )


'''
Single-poll multi-entity architecture:
CoordinatorEntity():
    GenericCoordinatedEntity():
        _attr_has_entity_name = True

        self._device = device
        self._device_id = entry.unique_id
        self._device_name = entry.title
        self._unique_id = unique_id
        self._model = entry.data[CONF_MODEL]
        self._mac = entry.data[CONF_MAC]
        self._manufacturer = entry.data[ATTR_MANUFACTURER]
        self._sw_version = entry.data[ATTR_SW_VERSION]
        self._hw_version = entry.data[ATTR_HW_VERSION]
        self._name = description.name

        self.entity_description = description

        @property
        def unique_id():
        property
        def device_info():
        @property
        def name():
        @property
        def available():
        @property
        def extra_state_attributes():
        # async def _try_command():

                async def _try_command():
                BaseLANMIoTCoordinatedEntity():
                    self._siid = description.siid
                    self._piid = description.piid
                    self._action = description.piid

                    async def async_turn_on():
                    async def async_turn_off():

                BaseMiioCoordinatedEntity():
                    async def _try_command():
                    async def async_turn_on():
                    async def async_turn_off():

'''


class ConnectXiaomiProtocolDevice:
    """Class to async connect to a Xiaomi Protocol Device."""

    def __init__(self, hass):
        """Initialize the entity."""
        self._hass = hass
        self._device = None
        self._device_info = None

    # @property
    # def device(self):
    #     """Return the class containing all connections to the device."""
    #     return self._device

    @property
    def device_info(self):
        """Return the class containing device info."""
        return self._device_info

    async def async_connect_device(self, host, token):
        """Connect to the Xiaomi Protocol Device."""
        _LOGGER.debug("Connect to Xiaomi Protocol device with host %s (token %s...)", host, token[:5])

        try:
            self._device = Device(host, token)
            self._device_info = await self._hass.async_add_executor_job(
                self._device.info
            )
        except DeviceException as error:
            if isinstance(error.__cause__, ChecksumError):
                raise AuthException(error) from error

            raise SetupException(
                f"DeviceException during setup of xiaomi device with host {host}"
            ) from error

        _LOGGER.debug(
            "host:%s, model:%s, sv:%s, hv:%s detected",
            host,
            self._device_info.model,
            self._device_info.firmware_version,
            self._device_info.hardware_version,
        )


class GenericCoordinatedEntity(CoordinatorEntity[_T]):
    """Representation of a base a coordinated Xiaomi Miio Entity."""

    _attr_has_entity_name = True

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the coordinated Xiaomi Miio Device."""
        super().__init__(coordinator)
        self._device = device
        self._device_id = entry.unique_id
        self._device_name = entry.title
        self._unique_id = unique_id
        self._model = entry.data[CONF_MODEL]
        self._mac = entry.data[CONF_MAC]
        self._manufacturer = entry.data[ATTR_MANUFACTURER]
        self._sw_version = entry.data[ATTR_SW_VERSION]
        self._hw_version = entry.data[ATTR_HW_VERSION]
        self._use_default_name_flag = entry.data[CONF_USE_DEFAULT_NAME_FLAG]

        self._has_heating = entry.data.get(CONF_HEATING_MODE) 
        self._temp_sensor = entry.data.get(CONF_TEMP_SENSOR) 
        self._humidity_sensor = entry.data.get(CONF_HUMIDITY_SENSOR)

        self._name = smart_title(description.name)
        self.name_slug = f'{self._device_name} {self._name}'.replace(" ", "_").lower()  # Convert name to slug format

        # Only non-LAN-MIoT entities (i.e. miio) use key as unique identifier
        if not getattr(description, "is_lanmiot", False):
            if description.key.startswith("virtual_"):
                self._key = description.key.split("virtual_")[1]
            else:
                self._key = description.key

        # Last 6 characters of MAC address
        mac_suffix = entry.data[CONF_MAC].replace(":", "").lower()[-4:]
        if self._use_default_name_flag:
            self.entity_id = f'{DOMAIN}.{self.name_slug}_{mac_suffix}'
        else:
            self.entity_id = f'{DOMAIN}.{self.name_slug}'

        self.entity_description = description


    @property
    def unique_id(self):
        """Return an unique ID."""
        return self._unique_id


    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        device_info = DeviceInfo(
            identifiers = {(DOMAIN, self._device_id)},
            manufacturer = self._manufacturer,
            sw_version = self._sw_version,
            hw_version = self._hw_version,
            model = self._model,
            name = self._device_name,
            configuration_url = f'https://home.miot-spec.com/s/{self._model}',
        )

        if self._mac is not None:
            device_info[ATTR_CONNECTIONS] = {(dr.CONNECTION_NETWORK_MAC, self._mac)}

        return device_info


    @property
    def name(self):
        """Return the name of this entity, if any."""
        return self._name


    @property
    def available(self) -> bool:
        """Return true when state is known."""
        if getattr(self.entity_description, 'available_depend_on_other_key_state', False):
            depend_key = self.entity_description.depend_key
            depend_key_judge_state = self.entity_description.depend_key_judge_state

            if not isinstance(depend_key_judge_state, (list, tuple)):
                depend_key_judge_state = [str(depend_key_judge_state)]
            else:
                depend_key_judge_state = [str(s) for s in depend_key_judge_state]

            depend_key_str_state = str(self.coordinator.data.get(depend_key, ""))

            _LOGGER.debug(f"available check: {depend_key}={depend_key_str_state}, expected in {depend_key_judge_state}")

            if super().available and depend_key_str_state not in depend_key_judge_state:
                return False

        return super().available

    # @property
    # def available(self) -> bool:
    #     """Return true when state is known."""
    #     if (
    #         super().available
    #         and not self.coordinator.data.is_on
    #         and not self.entity_description.available_with_device_off
    #     ):
    #         return False
    #     return super().available


    @property
    def extra_state_attributes(self):
        """Return the state attributes of the device."""
        # abc = f"{self._mac} {datetime.datetime.now().strftime('%Y%m%d_%H%M%S.%f')}"
        return {
            ATTR_MODEL: self._model,
            CONF_MAC: self._mac,
        }


    @classmethod
    def _extract_value_from_attribute(cls, state, attribute):
        _LOGGER.debug(
            "Extracting attribute %s from state type %s",
            attribute,
            type(state).__name__,
        )

        # Stage 1: Extract raw value based on state container type
        try:
            if isinstance(state, dict):  # MIoT protocol returns a dict
                value = state.get(attribute)
            elif hasattr(state, attribute):  # miio protocol returns a status object
                value = getattr(state, attribute)
            else:
                _LOGGER.warning(
                    "Unrecognized state type or missing attribute (type=%s, attribute=%s)",
                    type(state).__name__,
                    attribute,
                )
                return None
        except Exception as e:
            _LOGGER.error("Attribute extraction error: %s", str(e))
            return None

        # Stage 2: Special type conversions
        if isinstance(value, datetime.timedelta):
            return cls._parse_time_delta(value)
        if isinstance(value, datetime.time):
            return cls._parse_datetime_time(value)
        if isinstance(value, datetime.datetime):
            return cls._parse_datetime_datetime(value)

        # Stage 3: Null value handling
        if value is None:
            _LOGGER.debug("Attribute %s is None, this is unexpected", attribute)

        return value


    @staticmethod
    def _parse_time_delta(timedelta: datetime.timedelta) -> int:
        return int(timedelta.total_seconds())


    @staticmethod
    def _parse_datetime_time(initial_time: datetime.time) -> str:
        time = datetime.datetime.now().replace(
            hour=initial_time.hour, minute=initial_time.minute, second=0, microsecond=0
        )

        if time < datetime.datetime.now():
            time += datetime.timedelta(days=1)

        return time.isoformat()


    @staticmethod
    def _parse_datetime_datetime(time: datetime.datetime) -> str:
        return time.isoformat()


class BaseLANMIoTCoordinatedEntity(GenericCoordinatedEntity):
    """Representation of a base a coordinated Xiaomi Miio Entity."""

    # _attr_has_entity_name = True

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the coordinated Xiaomi Miio Device."""
        super().__init__(device, entry, unique_id, coordinator, description)

        self._siid = description.siid
        self._piid = description.piid


    async def _try_command(self, mask_error, func, *args, **kwargs):
        try:
            result = await self.hass.async_add_executor_job(partial(func, *args, **kwargs))
            _LOGGER.debug('Response received from %s: %s', self._name, result)
            if type(result) == list:
                return result[0]["code"] == MIOT_SET_SUCCESS
            elif type(result) == dict:
                # MIoT action returns a dict result
                return result["code"] == MIOT_SET_SUCCESS
        except DeviceException as exc:
            if self.available:
                _LOGGER.error(mask_error, exc)
                # self.available = False
            return False


    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on an option of the miio device."""
        result = await self._try_command(
            f"Turning the entity {self._name} on failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":self.turn_on_key}]
        )

        if result:
            self._attr_is_on = True
            self.async_write_ha_state()


    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off an option of the miio device."""
        result = await self._try_command(
            f"Turning the entity {self._name} off failed.",
            self._device.send,
            'set_properties', [{"siid":self._siid, "piid":self._piid, "value":self.turn_off_key}]
        )

        if result:
            self._attr_is_on = False
            self.async_write_ha_state()


class BaseMiioCoordinatedEntity(GenericCoordinatedEntity):
    """Representation of a base coordinated Xiaomi Miio Entity."""

    def __init__(self, device, entry, unique_id, coordinator, description):
        """Initialize the coordinated Xiaomi Miio Device."""
        super().__init__(device, entry, unique_id, coordinator, description)


    async def _try_command(self, mask_error, func, *args, **kwargs):
        try:
            result = await self.hass.async_add_executor_job(partial(func, *args, **kwargs))
            _LOGGER.debug('Response received from %s, %s: %s', self._name, *args, result)
            return result == SUCCESS
        except DeviceException as exc:
            if self.available:
                _LOGGER.error(mask_error, exc)
                # self._available = False
            return False


    async def async_turn_on(self, **kwargs):
        # result = await self._try_command('Turning on failed.', self.turn_on)
        result = await self._try_command('Turning on failed.',  self._device.on)

        if result:
            self._attr_is_on = True
            self.async_write_ha_state()


    async def async_turn_off(self, **kwargs):
        # result = await self._try_command('Turning off failed.', self.turn_off)
        result = await self._try_command('Turning off failed.', self._device.off)

        if result:
            self._attr_is_on = False
            self.async_write_ha_state()

