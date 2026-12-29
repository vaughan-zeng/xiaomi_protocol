"""Config flow to configure Xiaomi Protocol devices."""
import logging
from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType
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
        self._input_step = "user"


    def _show_input_form(self, errors=None, model=None):
        """Show the original input step, retaining non-secret input only."""
        host = vol.Required(CONF_HOST, default=self.host) if self.host else vol.Required(CONF_HOST)
        name = vol.Optional(CONF_NAME, description={"suggested_value": self._name}) if self._name else vol.Optional(CONF_NAME)
        schema = vol.Schema({
            host: str,
            vol.Required(CONF_TOKEN): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            name: str,
        })
        return self.async_show_form(
            step_id=self._input_step,
            data_schema=schema,
            errors=errors or {},
            description_placeholders={"host": self.host or "", "name": self.hostname or "", "model": model or ""},
        )

    async def _async_input(self, step, user_input):
        self._input_step = step
        if user_input is None:
            return self._show_input_form()
        self.host = user_input[CONF_HOST]
        self._name = user_input.get(CONF_NAME) or None
        self.token = user_input[CONF_TOKEN]
        self._cached_device_info = None
        if not isinstance(self.token, str) or len(self.token) != 32:
            return self._show_input_form({CONF_TOKEN: "invalid_token_length"})
        if any(char not in "0123456789abcdefABCDEF" for char in self.token):
            return self._show_input_form({CONF_TOKEN: "invalid_token_format"})
        if not self.host.strip():
            return self._show_input_form({"base": "cannot_connect"})
        _LOGGER.debug("Config flow for host %s", self.host)
        return await self.async_step_device()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Handle a user-initiated flow."""
        return await self._async_input("user", user_input)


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
        """Handle DHCP discovery confirmation."""
        return await self._async_input("dhcp_discovery", user_input)


    async def async_step_device(self, user_input=None):
        """Handle a flow initialized by the user to configure a Xiaomi Protocol device."""

        errors = {}

        if not self._cached_device_info:
            errors, self._cached_device_info = await self._async_validate_device()
            if errors:
                return self._show_input_form(errors)

        # Ensure device_info exists and is valid
        if not self._cached_device_info:
            errors["base"] = "cannot_connect"
            return self._show_input_form(errors)

        # Extract key device metadata in a single pass
        self.model = self._cached_device_info.model
        self.mac = format_mac(self._cached_device_info.mac_address)

        # Validate supported device model
        if self.model not in MODELS:
            self._cached_device_info = None
            return self._show_input_form({"base": "unknown_device"}, self.model)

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