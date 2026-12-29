"""Support for Xiaomi Protocol devices."""
import asyncio
import logging
import time
from typing import Any
from functools import partial

from miio import Device as MiioDevice, ChuangmiPlug, AirConditioningCompanionV3, Yeelight, DeviceException, RoborockVacuum
from miio.gateway import Gateway
from miio.miot_device import DeviceStatus, MiotDevice
# from miio.integrations.roborock.vacuum import RoborockVacuum

from .async_helpers import patch_miio_sync_calls
from miio import __version__ as miio_version
from packaging import version

from homeassistant.core import HomeAssistant, callback
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.const import (
    CONF_HOST,
    CONF_MODEL,
    CONF_TOKEN,
    Platform,
)

from .const import (
    CONF_USE_DEFAULT_NAME_FLAG,
    DOMAIN,
    MODELS,
    MAX_PROPERTIES,
    PROTOCOL,
    CAN_USE_STATUS,
    MODEL_COR_FEATURE_MAP,
    KEY_COORDINATOR,
    KEY_DEVICE,
    NO_SETUP_ENTRY,
    )
from datetime import timedelta

_LOGGER = logging.getLogger(__name__)


POLLING_TIMEOUT_SEC = 10
UPDATE_INTERVAL = timedelta(seconds=10)
LAST_CLEAN_REFRESH_INTERVAL_SEC = 300
_VACUUM_CLEANING_STATE_CODES = {5, 11, 17, 18}
_LAST_CLEAN_CACHE: dict[str, dict[str, Any]] = {}


async def _async_ping_host(host: str) -> bool:
    """Lightweight 1s ICMP ping to check if a powered-off device is reachable."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "ping",
            "-c",
            "1",
            "-W",
            "1",
            host,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        return (await proc.wait()) == 0
    except Exception:
        return True


def _get_device_host(device: Any) -> str | None:
    """Extract IP/host from MiioDevice, MiotDevice, or MiioCompositeDevice."""
    return (
        getattr(device, "ip", None)
        or getattr(getattr(device, "device", None), "ip", None)
        or getattr(device, "host", None)
    )

class MiioCompositeDevice:
    """Composite device wrapper combining generic MiioDevice with specialized device classes."""
    def __init__(self, host: str, token: str):
        self.host = host
        self.token = token

        # Core device instances
        self.device = MiioDevice(host, token)
        self.gateway = Gateway(host, token)
        self.ac_v3 = AirConditioningCompanionV3(host, token)
    

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, config):
    """Set up integration."""
    try:
        from miio import __version__ as miio_version
        if version.parse(miio_version) < version.parse("0.5.9"):
            _LOGGER.error("Requires python-miio>=0.5.9")
            return False
            
        patch_miio_sync_calls()
        return True
        
    except ImportError:
        _LOGGER.error("python-miio not installed")
        return False


@callback
def get_platforms(config_entry):
    """Return the platforms belonging to a config_entry."""
    host = config_entry.data[CONF_HOST]
    model = config_entry.data[CONF_MODEL]

    if model in list(MODELS.keys()):
        platforms = list(MODEL_COR_FEATURE_MAP[model].keys())
        platforms = [x for x in platforms if x != NO_SETUP_ENTRY]
        _LOGGER.debug("Host %s (%s) platforms: %s", host, model, platforms)
        return platforms

    _LOGGER.error(
        "Unsupported device found! Please create an issue at "
        "https://github.com/vaughan-zeng/xiaomi_protocol/issues "
        "and provide the following data: %s",
        model,
    )
    return []


def _async_update_coordinator_miot_data(hass, device, model, other_key):
    host = _get_device_host(device)
    is_offline = False
    first_run = True

    async def update():
        """Fetch data from the device using async_add_executor_job."""
        nonlocal is_offline, first_run

        if (is_offline or first_run) and host and not await _async_ping_host(host):
            if not is_offline:
                _LOGGER.info("Host %s (%s) is offline, pausing miot polling until reachable", host, model)
                is_offline = True
            first_run = False
            raise UpdateFailed(f"Host {host} ({model}) is offline")
        first_run = False

        async def _async_fetch_data():
            """Fetch data from the device."""
            async with asyncio.timeout(POLLING_TIMEOUT_SEC):

                properties = await hass.async_add_executor_job(
                    partial(
                        device.get_properties_for_mapping,
                        max_properties=MODELS[model][MAX_PROPERTIES],
                    )
                )

                status_dict = {
                prop["did"]: prop["value"] if prop["code"] == 0 else None
                for prop in properties }

                _LOGGER.debug("Host %s, %s, miot, Got new status_dict: %s", device.ip, model, status_dict)
                return status_dict

        try:
            data = await _async_fetch_data()
            if is_offline:
                _LOGGER.info("Host %s (%s) is back online", host, model)
                is_offline = False
            return data
        except (DeviceException, asyncio.TimeoutError) as ex:
            if host and not await _async_ping_host(host):
                if not is_offline:
                    _LOGGER.info("Host %s (%s) went offline, pausing miot polling until reachable", host, model)
                    is_offline = True
                raise UpdateFailed(f"Host {host} ({model}) is offline") from ex
            if getattr(ex, "code", None) != -9999:
                raise UpdateFailed(ex) from ex
            _LOGGER.error("Host %s, %s, miot, got exception while fetching the state, trying again: %s", device.ip, model, ex)
        # Try to fetch the data a second time after error code -9999
        try:
            data = await _async_fetch_data()
            if is_offline:
                _LOGGER.info("Host %s (%s) is back online", host, model)
                is_offline = False
            return data
        except (DeviceException, asyncio.TimeoutError) as ex:
            raise UpdateFailed(ex) from ex

    return update


async def _fetch_lumi_gateway_v3(hass, device, model):
    device_state = {}
    # Alarm module and illuminance sensor
    try:
        response = await hass.async_add_executor_job(device.device.send, "get_prop", ["arming", "illumination"])
        # _LOGGER.debug("Host %s, %s, alarm & illumination status_list: %s", device.device.ip, model, response)
        device_state['alarm'] = response[0]
        device_state['illumination'] = response[1]
    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid alarm/illumination response") from err
    # Radio module
    try:
        response = await hass.async_add_executor_job(device.device.send, "get_prop_fm",[])
        # {'current_program': 764, 'current_progress': 0, 'current_volume': 40, 'current_status': 'pause'}
        # _LOGGER.debug("Host %s, %s, radio status_dict: %s", device.device.ip, model, response)
        device_state['current_program'] = response['current_program']
        device_state['current_progress'] = response['current_progress']
        device_state['current_volume'] = response['current_volume']
        device_state['current_status'] = response['current_status']
    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid radio response") from err
    # Light state
    # mi_device = Gateway(device.ip, device.token)
    try:
        response = await hass.async_add_executor_job(device.gateway.light.rgb_status)
        # {'is_on': True, 'brightness': 90, 'rgb': (255, 255, 255)}
        # _LOGGER.debug("Host %s, %s, light status_dict: %s", device.device.ip, model, response)
        device_state['is_on'] = response['is_on']
        device_state['brightness'] = response['brightness']
        device_state['rgb'] = response['rgb']

        _LOGGER.debug("Host %s, %s, lumi_gateway_v3 all device_state: %s", device.device.ip, model, device_state)

    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid light response") from err
    if any(device_state[key] is None for key in ("illumination", "current_volume", "brightness", "rgb", "is_on", "alarm")):
        raise UpdateFailed(f"{model}: incomplete device response")
    return device_state


async def _fetch_lumi_acpartner_v3(hass, device, model):
    device_state = {}
    # Alarm module
    try:
        response = await hass.async_add_executor_job(device.device.send, "get_prop", ["arming"])
        # _LOGGER.debug("Host %s, %s, alarm & illumination status_list: %s", device.device.ip, model, response)
        device_state['alarm'] = response[0]
    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid alarm response") from err
    # Radio module
    try:
        response = await hass.async_add_executor_job(device.device.send, "get_prop_fm",[])
        # {'current_program': 764, 'current_progress': 0, 'current_volume': 40, 'current_status': 'pause'}
        # _LOGGER.debug("Host %s, %s, radio status_dict: %s", device.device.ip, model, response)
        device_state['current_program'] = response['current_program']
        device_state['current_progress'] = response['current_progress']
        device_state['current_volume'] = response['current_volume']
        device_state['current_status'] = response['current_status']
    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid radio response") from err
    # Socket and AC state
    # mi_device = AirConditioningCompanionV3(device.ip, device.token)
    try:
        response = await hass.async_add_executor_job(device.ac_v3.status)
        '''
        <AirConditioningCompanionStatus 
        air_condition_brand=519 
        air_condition_configuration=01211901 
        air_condition_model=b'\x01\x05\x02\x07\x00\x01\x17g\x01' 
        air_condition_remote=71527 
        device_type=5 
        fan_speed=FanSpeed.High 
        is_on=False 
        led=True 
        load_power=0 
        mode=OperationMode.Cool 
        model_format=1 
        power=off 
        power_socket=off 
        state_format=1 
        swing_mode=SwingMode.Off 
        target_temperature=25>
        '''
        # _LOGGER.debug("Host %s, %s, plug & AC status_list: %s", device.device.ip, model, response)
        # value = getattr(state, attribute)
        # device_state[""] = getattr(response, "")

        # device_state["air_condition_brand"] = getattr(response, "air_condition_brand")
        # device_state["air_condition_configuration"] = getattr(response, "air_condition_configuration")
        device_state["air_condition_model"] = getattr(response, "air_condition_model")
        # device_state["device_type"] = getattr(response, "device_type")
        # device_state["model_format"] = getattr(response, "model_format")
        # device_state["state_format"] = getattr(response, "state_format")
        device_state['led'] = getattr(response, 'led')
        device_state['power_socket'] = getattr(response, 'power_socket')
        device_state['load_power'] = getattr(response, 'load_power')
        device_state['is_on'] = getattr(response, 'is_on')
        device_state['power'] = getattr(response, 'power')
        device_state['mode'] = getattr(response, 'mode')
        device_state['fan_speed'] = getattr(response, 'fan_speed')
        device_state['swing_mode'] = getattr(response, 'swing_mode')
        device_state['target_temperature'] = getattr(response, 'target_temperature')

        _LOGGER.debug("Host %s, %s, lumi_acpartner_v3 all device_state: %s", device.device.ip, model, device_state)

    except (DeviceException, asyncio.TimeoutError):
        raise
    except Exception as err:
        raise UpdateFailed(f"{model}: invalid AC/socket response") from err
    if any(device_state[key] is None for key in ("current_volume", "air_condition_model", "led", "power_socket", "load_power", "is_on", "power", "mode", "fan_speed", "swing_mode", "target_temperature", "alarm")):
        raise UpdateFailed(f"{model}: incomplete device response")
    return device_state

async def _fetch_chunmi_juicer_a1(hass, device, model):
    device_state = {}
    response = await hass.async_add_executor_job(device.send, "get_prop", ["All"])
    _LOGGER.debug("Host %s, %s, chunmi.juicer.a1 response: %s", device.ip, model, response)
    for i, value in enumerate(response):
        device_state[f"dict{i}"] = value

    return device_state


async def _fetch_generic_model(hass, device, model, properties):
    device_state = {}
    if MODELS[model][CAN_USE_STATUS]:
        status_object = await hass.async_add_executor_job(device.status)
        _LOGGER.debug("Host %s, %s, miio, Got new status object status_object: %s", device.ip, model, status_object)

        consumable_object = None
        if model in ["roborock.vacuum.a23", "rockrobo.vacuum.v1"]:
            consumable_object = await hass.async_add_executor_job(device.consumable_status)
            _LOGGER.debug("Host %s, %s, miio, Got new status object consumable_object: %s", device.ip, model, consumable_object)

        device_state = CombinedStatus(status_object, consumable_object)

        if model in ["roborock.vacuum.a23", "rockrobo.vacuum.v1"]:
            cache_key = getattr(device, "ip", model)
            now_ts = time.monotonic()
            state_code = getattr(status_object, "state_code", None)
            cache_entry = _LAST_CLEAN_CACHE.get(cache_key)
            was_cleaning = (
                cache_entry is not None
                and cache_entry.get("last_state_code") in _VACUUM_CLEANING_STATE_CODES
            )
            just_finished_cleaning = was_cleaning and state_code not in _VACUUM_CLEANING_STATE_CODES
            need_refresh = (
                cache_entry is None
                or just_finished_cleaning
                or (now_ts - cache_entry.get("fetched_at", 0.0)) >= LAST_CLEAN_REFRESH_INTERVAL_SEC
            )
            if need_refresh:
                try:
                    details = await hass.async_add_executor_job(device.last_clean_details)
                    cache_entry = {
                        "details": details,
                        "fetched_at": now_ts,
                        "last_state_code": state_code,
                    }
                    _LAST_CLEAN_CACHE[cache_key] = cache_entry
                except Exception as err:
                    _LOGGER.debug("Host %s, %s, failed to fetch last_clean_details: %s", device.ip, model, err)
                    if cache_entry is not None:
                        cache_entry["last_state_code"] = state_code
            else:
                cache_entry["last_state_code"] = state_code

            details = cache_entry.get("details") if cache_entry else None
            if details is not None:
                start_dt = getattr(details, "start", None)
                end_dt = getattr(details, "end", None)
                device_state.last_clean_start = start_dt.timestamp() if hasattr(start_dt, "timestamp") else None
                device_state.last_clean_end = end_dt.timestamp() if hasattr(end_dt, "timestamp") else None
                device_state.last_clean_duration = getattr(details, "duration", None)
                device_state.last_clean_area = getattr(details, "area", None)

        _LOGGER.debug("Host %s, %s, miio, Got new status object device_state: %s", device.ip, model, vars(device_state))

    else:
        state = await hass.async_add_executor_job(
            partial(
                device.get_properties,
                properties = properties,
                max_properties=MODELS[model][MAX_PROPERTIES],
            )
        )

        state_dict = dict(zip(properties, state))
        _LOGGER.debug("Host %s, %s, miio, Got new status dict: %s", device.ip, model, state_dict)
        device_state = state_dict

    return device_state


class CombinedStatus:
    def __init__(self, *objects):
        for obj in objects:
            if obj is None:
                continue
            for key in dir(obj):
                if key.startswith("_") or key == "wifi_led":
                    continue
                try:
                    value = getattr(obj, key)
                    if not callable(value):
                        setattr(self, key, value)
                except Exception:
                    pass


def _async_update_coordinator_miio_data(hass, device, model, properties):
    host = _get_device_host(device)
    is_offline = False
    first_run = True

    async def update():
        """Fetch data from the device using async_add_executor_job."""
        nonlocal is_offline, first_run

        if (is_offline or first_run) and host and not await _async_ping_host(host):
            if not is_offline:
                _LOGGER.info("Host %s (%s) is offline, pausing miio polling until reachable", host, model)
                is_offline = True
            first_run = False
            raise UpdateFailed(f"Host {host} ({model}) is offline")
        first_run = False

        async def _async_fetch_data():
            """Fetch data from the device."""
            async with asyncio.timeout(POLLING_TIMEOUT_SEC):

                if model in ["lumi.gateway.v3"]:
                    device_state = await _fetch_lumi_gateway_v3(hass, device, model)

                elif model in ["lumi.acpartner.v3"]:
                    device_state = await _fetch_lumi_acpartner_v3(hass, device, model)

                elif model in ["chunmi.juicer.a1"]:
                    device_state = await _fetch_chunmi_juicer_a1(hass, device, model)

                else:
                    device_state = await _fetch_generic_model(hass, device, model, properties)

                return device_state

        try:
            data = await _async_fetch_data()
            if is_offline:
                _LOGGER.info("Host %s (%s) is back online", host, model)
                is_offline = False
            return data
        except (DeviceException, asyncio.TimeoutError) as ex:
            if host and not await _async_ping_host(host):
                if not is_offline:
                    _LOGGER.info("Host %s (%s) went offline, pausing miio polling until reachable", host, model)
                    is_offline = True
                raise UpdateFailed(f"Host {host} ({model}) is offline") from ex
            if getattr(ex, "code", None) != -9999:
                raise UpdateFailed(ex) from ex
            _LOGGER.error("Host %s, %s, miio, got exception while fetching the state, trying again: %s", host, model, ex)
        # Try to fetch the data a second time after error code -9999
        try:
            data = await _async_fetch_data()
            if is_offline:
                _LOGGER.info("Host %s (%s) is back online", host, model)
                is_offline = False
            return data
        except (DeviceException, asyncio.TimeoutError) as ex:
            raise UpdateFailed(ex) from ex

    return update


async def async_create_mi_device_and_coordinator(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set up a data coordinator and one miot device to service multiple entities."""
    model: str = entry.data[CONF_MODEL]
    host = entry.data[CONF_HOST]
    token = entry.data[CONF_TOKEN]
    device_name = entry.title
    mi_device: MiioDevice | MiioCompositeDevice | None = None
    coordinator_class: type[DataUpdateCoordinator[Any]] = DataUpdateCoordinator

    _LOGGER.debug("Initializing xiaomi protocol device with host %s, %s", host, model)

    if MODELS[model][PROTOCOL] == "miot":
        update_method = _async_update_coordinator_miot_data
        mapping={}
        for platform in MODEL_COR_FEATURE_MAP[model].keys():
            if platform != Platform.BUTTON:
                mapping_p = {
                    feather.name:{"siid":feather.siid, "piid":feather.piid}
                    for feather in MODEL_COR_FEATURE_MAP[model][platform]
                    if feather.siid != 0
                }
                mapping.update(mapping_p)

        mi_device = MiotDevice(host, token, mapping=mapping)
        other_key = None

    else:
        update_method = _async_update_coordinator_miio_data
        props=[]
        for platform in MODEL_COR_FEATURE_MAP[model].keys():
            props_p = [
                feather.key
                for feather in MODEL_COR_FEATURE_MAP[model][platform]
            ]
            props.extend(props_p)

        # Remove duplicates while filtering out virtual keys
        props = list(set(props))
        props = [x for x in props if "virtual_" not in x]
        _LOGGER.debug("Coordinator miio properties for %s: %s", model, props)

        if model.startswith("yeelink."):
            # mi_device = Yeelight(host, token)
            mi_device = await hass.async_add_executor_job(Yeelight, host, token)
            other_key = props
        elif model in ["chuangmi.plug.m1", "chuangmi.plug.v3"]:
            mi_device = ChuangmiPlug(host, token)
            other_key = props
        elif model in ["lumi.gateway.v3", "lumi.acpartner.v3"]:
            mi_device = MiioCompositeDevice(host, token)
            other_key = props
        elif model in ["roborock.vacuum.a23", "rockrobo.vacuum.v1"]:
            mi_device = RoborockVacuum(host, token)
            other_key = props
        else:
            mi_device = MiioDevice(host, token)
            other_key = props

    # Create update Xiaomi Protocol device and coordinator
    coordinator = coordinator_class(
        hass,
        _LOGGER,
        config_entry=entry,
        name=device_name,
        update_method=update_method(hass, mi_device, model, other_key),
        # Polling interval. Will only be polled if there are subscribers.
        update_interval=UPDATE_INTERVAL,
    )

    hass.data[DOMAIN][entry.entry_id] = {
        KEY_DEVICE: mi_device,
        KEY_COORDINATOR: coordinator,
    }

    # Trigger first data fetch
    await coordinator.async_config_entry_first_refresh()


async def async_setup_device_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the Xiaomi Protocol device component from a config entry."""
    platforms = get_platforms(entry)
    await async_create_mi_device_and_coordinator(hass, entry)

    if not platforms:
        return False

    await hass.config_entries.async_forward_entry_setups(entry, platforms)

    entry.async_on_unload(entry.add_update_listener(update_listener))

    return True


async def update_listener(hass: HomeAssistant, config_entry: ConfigEntry) -> None:
    """Handle options update."""
    await hass.config_entries.async_reload(config_entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    platforms = get_platforms(config_entry)

    unload_ok = await hass.config_entries.async_unload_platforms(
        config_entry, platforms
    )

    if unload_ok:
        hass.data[DOMAIN].pop(config_entry.entry_id)

    return unload_ok


async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry):
    """Migrate old entry."""
    _LOGGER.debug("Migrating from version %s", config_entry.version)

    if config_entry.version == 1:
        # Create updated config data dictionary
        new_data = {**config_entry.data}
        
        # Add optional sensor and heating fields for AC Partner
        if new_data.get(CONF_MODEL) == "lumi.acpartner.v3":
            new_data.update({
                "has_heating": False,
                "temp_sensor": None,
                "humidity_sensor": None
            })

        # Update config entry and bump schema to version 2
        hass.config_entries.async_update_entry(
            config_entry,
            data = new_data,
            version = 2  # Bump schema version
        )
        _LOGGER.info("Migration to version %s successful", config_entry.version)
        return True


    if config_entry.version == 2:
        # Create updated config data dictionary
        new_data = {**config_entry.data}

        # Migrate legacy CONF_USE_DEFAULT_NAME key to CONF_USE_DEFAULT_NAME_FLAG
        if "use_default_name" in new_data:
            new_data[CONF_USE_DEFAULT_NAME_FLAG] = new_data.pop("use_default_name")

        # Update config entry and bump schema to version 3
        hass.config_entries.async_update_entry(
            config_entry,
            data = new_data,
            version = 3
        )
        _LOGGER.info("Migration to version 3 successful")
        return True

    return False



async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up the Xiaomi Protocol components from a config entry."""

    if entry.version < 3:
        # Handle legacy config entry versions
        await async_migrate_entry(hass, entry)

    hass.data.setdefault(DOMAIN, {})

    return bool(
        await async_setup_device_entry(hass, entry)
    )

