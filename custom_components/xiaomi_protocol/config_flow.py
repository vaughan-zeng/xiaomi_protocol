"""Config flow to configure Xiaomi Protocol devices."""
import logging
from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.device_registry import format_mac
from homeassistant.const import (
    CONF_HOST,
    CONF_NAME,
    CONF_MODEL,
    CONF_TOKEN,
    CONF_MAC,
    CONF_DEVICE,
    ATTR_MANUFACTURER,
    ATTR_SW_VERSION,
    ATTR_HW_VERSION,
    ATTR_DEFAULT_NAME,
)

from .const import (
    CONF_FLOW_TYPE,
    CONF_USE_DEFAULT_NAME_FLAG,
    CONF_HEATING_MODE,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    DOMAIN,
    MODELS,
    PREFIX_MANUFACTURER_DICT,
    MODEL_LUMI_ACPARTNER_V3,
    AuthException,
    SetupException,
)

from .device import ConnectXiaomiProtocolDevice

_LOGGER = logging.getLogger(__name__)


DEVICE_CONFIG = vol.Schema({
    vol.Required(CONF_HOST): str,
    vol.Required(CONF_TOKEN): vol.All(str, vol.Length(min=32, max=32)),
    vol.Optional(CONF_NAME): str,
})

FUNC_CONFIG_SCHEMA = vol.Schema({
    vol.Optional(CONF_HEATING_MODE, default=False, description="Enable heating function"): bool,
    vol.Optional(CONF_TEMP_SENSOR, default="", description="Temperature sensor entity ID"): str,
    vol.Optional(CONF_HUMIDITY_SENSOR, default="", description="Humidity sensor entity ID"): str,
})



class XiaomiProtocolFlowHandler(config_entries.ConfigFlow, domain = DOMAIN):
    """Handle a Xiaomi Protocol config flow."""

    VERSION = 3

    def __init__(self) -> None:
        """Initialize."""
        self.host: str | None = None
        self.mac: str | None = None
        self.hostname: str | None = None
        self.token = None
        self.model = None
        self._name = None
        self._cached_device_info = None


    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Handle a flow initialized by the user."""
        # Invoked when a user initiates a flow via the user interface or when discovered 
        # and the matching and discovery step are not defined.

        errors: dict[str, str] = {}
        if user_input is not None:

            self.host = user_input[CONF_HOST]
            self.token = user_input[CONF_TOKEN]
            self._name = user_input[CONF_NAME] if user_input.get(CONF_NAME) else None
            _LOGGER.debug("User config flow for host %s (token %s...)", self.host, self.token[:5])

            return await self.async_step_device()

        return self.async_show_form(step_id="user", data_schema=DEVICE_CONFIG, errors=errors)


    async def async_step_dhcp(self, discovery_info: DhcpServiceInfo) -> FlowResult:
        """Handle DHCP discovery."""
        self.hostname = discovery_info.hostname
        self.host = discovery_info.ip
        self.mac = discovery_info.macaddress

        unique_id = self.mac
        await self.async_set_unique_id(unique_id)
        self._abort_if_unique_id_configured(updates={CONF_HOST: self.host})

        self.context["title_placeholders"] = {
            "name": self.hostname,
            "host": self.host,
        }

        return await self.async_step_dhcp_discovery()


    async def async_step_dhcp_discovery(self, user_input: dict[str, Any] | None = None) -> FlowResult:

        errors = {}
        if user_input is not None:

            self.host = user_input[CONF_HOST]
            self.token = user_input[CONF_TOKEN]
            self._name = user_input[CONF_NAME] if user_input.get(CONF_NAME) else None
            _LOGGER.debug("DHCP discovery config flow for host %s (token %s...)", self.host, self.token[:5])

            return await self.async_step_device()

        data_schema = vol.Schema({
            vol.Required(CONF_HOST, default=self.host): str,
            vol.Required(CONF_TOKEN): vol.All(str, vol.Length(min=32, max=32)),
            vol.Optional(CONF_NAME): str,
        })
        return self.async_show_form(
            step_id="dhcp_discovery", 
            data_schema=data_schema, 
            errors=errors,
            description_placeholders={
                "name": self.hostname,
            },
        )


    async def async_step_device(self, user_input=None):
        """Handle a flow initialized by the user to configure a Xiaomi Protocol device."""

        errors = {}

        if not self._cached_device_info:
            errors, self._cached_device_info = await self._async_validate_device()
            if errors:
                return self.async_show_form(step_id="device", errors=errors)

        # Ensure device_info exists and is valid
        if not self._cached_device_info:
            errors["base"] = "cannot_connect"
            return self.async_show_form(
                step_id="device",
                data_schema=DEVICE_CONFIG,
                errors=errors,
                description_placeholders={"host": self.host}
            )

        # Extract key device metadata in a single pass
        self.model = self._cached_device_info.model
        self.mac = format_mac(self._cached_device_info.mac_address)

        # Validate supported device model
        if self.model not in MODELS:
            return self.async_show_form(
                step_id="device",
                data_schema=DEVICE_CONFIG,
                errors={"base": "unknown_device"},
                description_placeholders={"host": self.host, "model": self.model}
            )

        # Set device name (default or user-provided)
        self.use_default_name_flag = self._name is None
        if self.use_default_name_flag:
            self._name = MODELS[self.model].get(ATTR_DEFAULT_NAME, self.model.replace('.', ' '))
        
        unique_id = format_mac(self._cached_device_info.mac_address).lower().replace(":", "")
        await self.async_set_unique_id(unique_id, raise_on_progress=False)
        self._abort_if_unique_id_configured()


        # For AC Partner, proceed to secondary sensor/function configuration step
        if self.model == MODEL_LUMI_ACPARTNER_V3:
            # Clear any stale values
            self.has_heating = False
            self.temp_sensor = None
            self.humidity_sensor = None
            _LOGGER.debug("Detected AC Partner V3 device")

            # Show secondary configuration form
            return await self.async_step_fun_con()
        
        return self._async_create_entry_with_cached_data()


    async def async_step_fun_con(self, user_input=None):
        """Handle the step to input temperature/humidity sensor entities for AC partner."""
        errors = {}
        
        # Show form on initial entry (no user input yet)
        if user_input is None:
            return self.async_show_form(step_id = "fun_con", data_schema = FUNC_CONFIG_SCHEMA, errors = errors)


        # Handle form submission
        self.has_heating = user_input[CONF_HEATING_MODE]
        temp_sensor = user_input.get(CONF_TEMP_SENSOR, "").strip() or None
        humidity_sensor = user_input.get(CONF_HUMIDITY_SENSOR, "").strip() or None

        _LOGGER.debug(f"Heating mode input: {user_input.get(CONF_HEATING_MODE)}")

            
        # Validate entity ID format and existence
        if temp_sensor and not temp_sensor.startswith("sensor."):
            errors[CONF_TEMP_SENSOR] = "invalid_entity_format"
            if not await self._async_validate_entity(temp_sensor):
                errors[CONF_TEMP_SENSOR] = "entity_not_found"

        if humidity_sensor and not humidity_sensor.startswith("sensor."):
            errors[CONF_HUMIDITY_SENSOR] = "invalid_entity_format"
            if  not await self._async_validate_entity(humidity_sensor):
                errors[CONF_HUMIDITY_SENSOR] = "entity_not_found"

        if errors:
            return self.async_show_form(step_id = "fun_con", data_schema = FUNC_CONFIG_SCHEMA, errors = errors)
        
        # Store validated values on flow instance
        self.temp_sensor = temp_sensor if temp_sensor else None
        self.humidity_sensor = humidity_sensor if humidity_sensor else None

        return self._async_create_entry_with_cached_data()


    async def _async_validate_entity(self, entity_id: str) -> bool:
        """Check if an entity exists in HA."""
        # if not entity_id.startswith("sensor."):
        #     return False

        return self.hass.states.get(entity_id) is not None
    

    async def _async_validate_device(self) -> tuple[dict, Any]:
        """Validate device connection and return (errors, device_info)."""
        try:
            connect_device = ConnectXiaomiProtocolDevice(self.hass)
            await connect_device.async_connect_device(self.host, self.token)
            return {}, connect_device.device_info
        except AuthException:
            return {"base": "wrong_token"}, None
        except SetupException:
            return {"base": "cannot_connect"}, None
        

    def _build_config_data(self, device_info) -> dict:
        return {
            CONF_FLOW_TYPE: CONF_DEVICE,
            CONF_HOST: self.host,
            CONF_TOKEN: self.token,
            CONF_MODEL: self.model,
            CONF_MAC: self.mac,
            CONF_USE_DEFAULT_NAME_FLAG: self.use_default_name_flag,
            ATTR_MANUFACTURER: PREFIX_MANUFACTURER_DICT.get(self.model.split(".", 1)[0], "Xiaomi"),
            ATTR_SW_VERSION: device_info.raw.get("fw_ver"),
            ATTR_HW_VERSION: device_info.raw.get("hw_ver"),
            **({CONF_HEATING_MODE: self.has_heating, CONF_TEMP_SENSOR: self.temp_sensor, CONF_HUMIDITY_SENSOR: self.humidity_sensor}
            if self.model == MODEL_LUMI_ACPARTNER_V3 else {})
        }
    
    def _async_create_entry_with_cached_data(self):
        """Create config entry using cached device metadata."""
        return self.async_create_entry(
            title = self._name,
            data = self._build_config_data(self._cached_device_info)
        )