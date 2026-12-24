"""Support for Xiaomi Protocol Vacuum devices (Roborock)."""
from __future__ import annotations

from functools import partial
import logging
from typing import Any

from miio import DeviceException

from homeassistant.components.vacuum import (
    StateVacuumEntity,
    VacuumEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_MODEL, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

try:
    from homeassistant.components.vacuum import VacuumActivity

    HAS_VACUUM_ACTIVITY = True
except ImportError:
    from homeassistant.components.vacuum import (
        STATE_CLEANING,
        STATE_DOCKED,
        STATE_ERROR,
        STATE_IDLE,
        STATE_PAUSED,
        STATE_RETURNING,
    )

    VacuumActivity = None
    HAS_VACUUM_ACTIVITY = False

from .const import (
    DOMAIN,
    KEY_COORDINATOR,
    KEY_DEVICE,
    MODEL_COR_FEATURE_MAP,
)
from .device import BaseMiioCoordinatedEntity

_LOGGER = logging.getLogger(__name__)

PLATFORM = Platform.VACUUM

DEFAULT_FAN_SPEEDS: dict[str, int] = {
    "Silent": 101,
    "Balanced": 102,
    "Turbo": 103,
    "Max": 104,
    "Gentle": 105,
}

if HAS_VACUUM_ACTIVITY:
    STATE_CODE_TO_ACTIVITY = {
        1: VacuumActivity.IDLE,       # Starting
        2: VacuumActivity.IDLE,       # Charger disconnected
        3: VacuumActivity.IDLE,       # Idle
        4: VacuumActivity.CLEANING,   # Remote control active
        5: VacuumActivity.CLEANING,   # Cleaning
        6: VacuumActivity.RETURNING,  # Returning home
        7: VacuumActivity.CLEANING,   # Manual mode
        8: VacuumActivity.DOCKED,     # Charging
        9: VacuumActivity.ERROR,      # Charging problem
        10: VacuumActivity.PAUSED,    # Paused
        11: VacuumActivity.CLEANING,  # Spot cleaning
        12: VacuumActivity.ERROR,     # Error
        13: VacuumActivity.IDLE,      # Shutting down
        14: VacuumActivity.DOCKED,    # Updating
        15: VacuumActivity.RETURNING, # Docking
        16: VacuumActivity.CLEANING,  # Going to target
        17: VacuumActivity.CLEANING,  # Zoned cleaning
        18: VacuumActivity.CLEANING,  # Segment cleaning
        22: VacuumActivity.DOCKED,    # Emptying bin
        23: VacuumActivity.DOCKED,    # Washing mop
        26: VacuumActivity.RETURNING, # Going to wash mop
        100: VacuumActivity.DOCKED,   # Charging complete
        101: VacuumActivity.ERROR,    # Device offline
    }
else:
    STATE_CODE_TO_ACTIVITY = {
        1: STATE_IDLE,
        2: STATE_IDLE,
        3: STATE_IDLE,
        4: STATE_CLEANING,
        5: STATE_CLEANING,
        6: STATE_RETURNING,
        7: STATE_CLEANING,
        8: STATE_DOCKED,
        9: STATE_ERROR,
        10: STATE_PAUSED,
        11: STATE_CLEANING,
        12: STATE_ERROR,
        13: STATE_IDLE,
        14: STATE_DOCKED,
        15: STATE_RETURNING,
        16: STATE_CLEANING,
        17: STATE_CLEANING,
        18: STATE_CLEANING,
        22: STATE_DOCKED,
        23: STATE_DOCKED,
        26: STATE_RETURNING,
        100: STATE_DOCKED,
        101: STATE_ERROR,
    }


def _build_supported_features() -> VacuumEntityFeature:
    features = (
        VacuumEntityFeature.START
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.STOP
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.FAN_SPEED
        | VacuumEntityFeature.SEND_COMMAND
        | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.CLEAN_SPOT
    )
    opt_names = ("STATUS", "STATE") if HAS_VACUUM_ACTIVITY else ("BATTERY", "STATUS", "STATE")
    for opt_name in opt_names:
        opt_flag = getattr(VacuumEntityFeature, opt_name, None)
        if opt_flag is not None:
            features |= opt_flag
    return features


def _load_fan_speeds_sync(device: Any, model: str) -> dict[str, int]:
    """Load fan speed presets in executor thread to avoid blocking the event loop."""
    try:
        presets = device.fan_speed_presets()
        if isinstance(presets, dict) and presets:
            return presets
    except Exception as exc:
        _LOGGER.debug("Using fallback fan speed presets for %s: %s", model, exc)
    return dict(DEFAULT_FAN_SPEEDS)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Xiaomi Protocol vacuum from a config entry."""
    model: str = config_entry.data[CONF_MODEL]
    device_unique_id = config_entry.unique_id
    device = hass.data[DOMAIN][config_entry.entry_id][KEY_DEVICE]
    coordinator = hass.data[DOMAIN][config_entry.entry_id][KEY_COORDINATOR]

    fan_speeds = await hass.async_add_executor_job(_load_fan_speeds_sync, device, model)

    descriptions = MODEL_COR_FEATURE_MAP[model].get(PLATFORM, [])
    entities = [
        MiioCoordinatedVacuum(
            device,
            config_entry,
            f"{device_unique_id}_{description.key}",
            coordinator,
            description,
            fan_speeds,
        )
        for description in descriptions
    ]
    async_add_entities(entities)


class MiioCoordinatedVacuum(BaseMiioCoordinatedEntity, StateVacuumEntity):
    """Representation of a Xiaomi Protocol Roborock Vacuum."""

    _attr_supported_features = _build_supported_features()

    def __init__(self, device, entry, unique_id, coordinator, description, fan_speeds: dict[str, int]):
        """Initialize the vacuum entity."""
        super().__init__(device, entry, unique_id, coordinator, description)
        self._fan_speeds: dict[str, int] = fan_speeds
        self._fan_speeds_reverse: dict[int, str] = {
            val: key for key, val in self._fan_speeds.items()
        }
        self._sync_state_from_coordinator()

    def _sync_state_from_coordinator(self) -> None:
        data = self.coordinator.data
        if not data:
            return

        state_code = getattr(data, "state_code", None)
        mapped_state = STATE_CODE_TO_ACTIVITY.get(state_code)
        if HAS_VACUUM_ACTIVITY:
            self._attr_activity = mapped_state
        else:
            self._attr_state = mapped_state
            battery = getattr(data, "battery", None)
            if battery is not None:
                self._attr_battery_level = int(battery)

        fanspeed = getattr(data, "fanspeed", None)
        if fanspeed is not None:
            self._attr_fan_speed = self._fan_speeds_reverse.get(int(fanspeed), str(fanspeed))

    @property
    def fan_speed_list(self) -> list[str]:
        """Get the list of available fan speed steps."""
        return list(self._fan_speeds.keys())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes from Roborock status."""
        attrs = dict(super().extra_state_attributes or {})
        data = self.coordinator.data
        if not data:
            return attrs

        for attr_name in (
            "state",
            "state_code",
            "error",
            "error_code",
            "got_error",
            "clean_area",
            "in_segment_cleaning",
            "in_zone_cleaning",
            "is_water_box_attached",
            "is_water_box_carriage_attached",
            "is_water_shortage",
        ):
            val = getattr(data, attr_name, None)
            if val is not None:
                attrs[attr_name] = val

        clean_time = getattr(data, "clean_time", None)
        if clean_time is not None:
            attrs["clean_time_minutes"] = round(clean_time.total_seconds() / 60, 1)

        return attrs

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        if not self.coordinator.data:
            return
        self._sync_state_from_coordinator()
        self.async_write_ha_state()

    async def _run_vacuum_command(self, description: str, func, *args, **kwargs) -> None:
        try:
            await self.hass.async_add_executor_job(partial(func, *args, **kwargs))
        except DeviceException as exc:
            _LOGGER.error("Vacuum command '%s' failed for %s: %s", description, self.entity_id, exc)
            return
        await self.coordinator.async_request_refresh()

    async def async_start(self) -> None:
        """Start or resume the cleaning task."""
        await self._run_vacuum_command("start", self._device.start)

    async def async_pause(self) -> None:
        """Pause the cleaning task."""
        await self._run_vacuum_command("pause", self._device.pause)

    async def async_stop(self, **kwargs: Any) -> None:
        """Stop the vacuum cleaner."""
        await self._run_vacuum_command("stop", self._device.stop)

    async def async_return_to_base(self, **kwargs: Any) -> None:
        """Set the vacuum cleaner to return to the dock."""
        await self._run_vacuum_command("home", self._device.home)

    async def async_clean_spot(self, **kwargs: Any) -> None:
        """Perform a spot clean-up."""
        await self._run_vacuum_command("spot", self._device.spot)

    async def async_locate(self, **kwargs: Any) -> None:
        """Locate the vacuum cleaner."""
        await self._run_vacuum_command("find", self._device.find)

    async def async_set_fan_speed(self, fan_speed: str, **kwargs: Any) -> None:
        """Set fan speed by preset name or numeric value."""
        speed_val: int | None = None
        if fan_speed in self._fan_speeds:
            speed_val = self._fan_speeds[fan_speed]
        else:
            for name, val in self._fan_speeds.items():
                if name.lower() == str(fan_speed).lower():
                    speed_val = val
                    break
        if speed_val is None:
            try:
                speed_val = int(fan_speed)
            except (TypeError, ValueError):
                _LOGGER.error(
                    "Invalid fan speed '%s' for %s. Valid presets: %s",
                    fan_speed,
                    self.entity_id,
                    list(self._fan_speeds.keys()),
                )
                return

        await self._run_vacuum_command("set_fan_speed", self._device.set_fan_speed, speed_val)

    async def async_send_command(
        self,
        command: str,
        params: dict[str, Any] | list[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Send raw miio command (e.g. app_segment_clean, app_zoned_clean, app_goto_target)."""
        await self._run_vacuum_command(
            f"raw_command:{command}",
            self._device.raw_command,
            command,
            params,
        )
