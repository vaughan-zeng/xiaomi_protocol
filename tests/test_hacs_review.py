"""Focused HACS #17097 regression tests; all device I/O is simulated."""
import asyncio
import logging
import threading
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from homeassistant.components.climate import HVACMode
from homeassistant.components.media_player import MediaPlayerEntityFeature
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_TOKEN, Platform
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.selector import TextSelector, TextSelectorType
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from miio import DeviceException
from miio.airconditioningcompanion import FanSpeed, Led, OperationMode, SwingMode

from custom_components.xiaomi_protocol import (
    _fetch_lumi_acpartner_v3,
    _fetch_lumi_gateway_v3,
    _async_update_coordinator_miio_data,
)
from custom_components.xiaomi_protocol import config_flow, device, media_player
from custom_components.xiaomi_protocol.climate import ACPartnerClimate
from custom_components.xiaomi_protocol.const import (
    AuthException, SetupException, DOMAIN, MODELS, MODEL_COR_FEATURE_MAP,
    PresetMode,
)
from custom_components.xiaomi_protocol.fan import LANMIoTCoordinatedFan
from custom_components.xiaomi_protocol.number import MiioCoordinatedNumber

pytestmark = pytest.mark.asyncio

@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow local custom integration discovery in the test HA instance."""

def input_data(host="192.0.2.1", token="0123456789abcdef" * 2, name="test device"):
    return {CONF_HOST: host, CONF_TOKEN: token, CONF_NAME: name}

def token_field(form):
    return next((key, value) for key, value in form["data_schema"].schema.items()
                if key.schema == CONF_TOKEN)

@pytest.mark.parametrize("source", ["user", "dhcp"])
@pytest.mark.parametrize("error", ["wrong_token", "cannot_connect", "unknown_device"])
async def test_config_flow_retry(hass, monkeypatch, caplog, source, error):
    caplog.set_level(logging.DEBUG, logger=__name__.split(".")[0])
    caplog.set_level(logging.DEBUG, logger="custom_components.xiaomi_protocol")
    bad, good = input_data(), input_data("192.0.2.2", "fedcba9876543210" * 2, "fixed")
    calls = []
    async def validate(self):
        calls.append((self.host, self.token))
        model = "unsupported.example" if self.host == bad[CONF_HOST] else "dmaker.fan.p10"
        if self.host == bad[CONF_HOST] and error != "unknown_device":
            return {"base": error}, None
        return {}, SimpleNamespace(model=model, mac_address="02:11:22:33:44:55", raw={})
    monkeypatch.setattr(config_flow.XiaomiProtocolFlowHandler, "_async_validate_device", validate)
    monkeypatch.setattr("custom_components.xiaomi_protocol.async_setup_entry", AsyncMock(return_value=True))
    kwargs = {"context": {"source": source}}
    if source == "dhcp":
        kwargs["data"] = DhcpServiceInfo(ip=bad[CONF_HOST], hostname="test", macaddress="021122334455")
    form = await hass.config_entries.flow.async_init(DOMAIN, **kwargs)
    assert form["type"] == FlowResultType.FORM
    step = "user" if source == "user" else "dhcp_discovery"
    assert form["step_id"] == step
    field, selector = token_field(form)
    assert isinstance(selector, TextSelector)
    assert selector.config["type"] == TextSelectorType.PASSWORD

    short = await hass.config_entries.flow.async_configure(form["flow_id"], {**bad, CONF_TOKEN: "short"})
    assert short["errors"] == {CONF_TOKEN: "invalid_token_length"}
    invalid = await hass.config_entries.flow.async_configure(form["flow_id"], {**bad, CONF_TOKEN: "z" * 32})
    assert invalid["errors"] == {CONF_TOKEN: "invalid_token_format"}
    assert calls == []
    failed = await hass.config_entries.flow.async_configure(form["flow_id"], bad)
    assert failed["type"] == FlowResultType.FORM and failed["step_id"] == step
    assert failed["errors"] == {"base": error}
    assert set(key.schema for key in failed["data_schema"].schema) == {CONF_HOST, CONF_TOKEN, CONF_NAME}
    field, selector = token_field(failed)
    assert "suggested_value" not in (field.description or {})
    assert len(hass.config_entries.async_entries(DOMAIN)) == 0

    success = await hass.config_entries.flow.async_configure(form["flow_id"], good)
    assert success["type"] == FlowResultType.CREATE_ENTRY
    assert success["data"][CONF_HOST] == good[CONF_HOST]
    assert success["data"][CONF_TOKEN] == good[CONF_TOKEN]
    assert calls == [(bad[CONF_HOST], bad[CONF_TOKEN]), (good[CONF_HOST], good[CONF_TOKEN])]
    logs = "\n".join(r.getMessage() for r in caplog.records if r.name.startswith("custom_components.xiaomi_protocol"))
    assert bad[CONF_TOKEN] not in logs and bad[CONF_TOKEN][:5] not in logs
    assert good[CONF_TOKEN] not in logs and good[CONF_TOKEN][:5] not in logs
    await hass.async_block_till_done()

async def test_connection_logging(hass, monkeypatch, caplog):
    token = "xy123" + "0" * 27
    info = SimpleNamespace(model="dmaker.fan.p10", firmware_version="1", hardware_version="1")
    monkeypatch.setattr(device, "Device", lambda *_: SimpleNamespace(info=lambda: info))
    caplog.set_level(logging.DEBUG, logger="custom_components.xiaomi_protocol.device")
    await device.ConnectXiaomiProtocolDevice(hass).async_connect_device("192.0.2.1", token)
    assert "192.0.2.1" in caplog.text
    assert token not in caplog.text and token[:5] not in caplog.text

def simulated_radio(hass):
    loop_thread = threading.get_ident()
    calls = []
    def send(command, payload):
        assert threading.get_ident() != loop_thread
        calls.append((command, payload))
        return {"chs": [{"id": 1}]} if payload["start"] == 0 else {"chs": []}
    fake = SimpleNamespace(hass=hass, entity_id="media_player.test", _device=SimpleNamespace(device=SimpleNamespace(send=send)))
    return fake, calls

async def test_radio_pagination_off_loop(hass):
    fake, calls = simulated_radio(hass)
    result = await media_player.MiioCoordinatedMediaPlayer._async_update_favorites(fake)
    assert result == [{"id": 1}]
    assert calls == [("get_channels", {"start": 0}), ("get_channels", {"start": 10})]

@pytest.mark.parametrize("entrypoint", ["async_added_to_hass", "async_turn_on"])
async def test_radio_entrypoints_use_executor(hass, monkeypatch, entrypoint):
    fake, calls = simulated_radio(hass)
    entity = object.__new__(media_player.MiioCoordinatedMediaPlayer)
    entity.hass = hass
    entity.entity_id = fake.entity_id
    entity._device = fake._device
    entity._station_list_total = [{"id": 1, "name": "Test Radio"}]
    entity._favorites_station_list = []
    monkeypatch.setattr(media_player.BaseMiioCoordinatedEntity, "async_added_to_hass", AsyncMock())
    entity._async_update_station_list = AsyncMock()
    entity._determine_entity_state = Mock()
    entity.async_write_ha_state = Mock()
    await getattr(entity, entrypoint)()
    assert calls == [("get_channels", {"start": 0}), ("get_channels", {"start": 10})]
    assert entity._attr_source_list == ["1 Test Radio"]

async def test_radio_offline_does_not_block_loop(hass):
    started = threading.Event()
    release = threading.Event()
    fake, _ = simulated_radio(hass)
    def slow_send(*_):
        started.set()
        release.wait(2)
        raise DeviceException("simulated offline device")
    fake._device.device.send = slow_send
    task = asyncio.create_task(media_player.MiioCoordinatedMediaPlayer._async_update_favorites(fake))
    try:
        async with asyncio.timeout(1):
            while not started.is_set():
                await asyncio.sleep(0.01)
        assert not task.done()
    finally:
        release.set()
        assert await asyncio.wait_for(task, 3) == []

async def test_radio_features_and_empty_favorites():
    for model in ("lumi.acpartner.v3", "lumi.gateway.v3"):
        desc = MODEL_COR_FEATURE_MAP[model][Platform.MEDIA_PLAYER][0]
        assert not desc.supported_features & MediaPlayerEntityFeature.PLAY_MEDIA
        assert desc.supported_features & MediaPlayerEntityFeature.PLAY
        assert desc.supported_features & MediaPlayerEntityFeature.SELECT_SOURCE
    fake = SimpleNamespace(_favorites_station_list=[], entity_id="media_player.test", _try_command=AsyncMock())
    for direction in ("next", "previous"):
        assert not await media_player.MiioCoordinatedMediaPlayer._async_change_station(fake, direction)
    fake._try_command.assert_not_called()

async def test_cp5_support_consistency():
    from pathlib import Path
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
    assert "cuco.plug.cp5d" in MODELS
    assert "\x60cuco.plug.cp5d\x60" in readme
    assert "\x60cuco.plug.cp5\x60" not in readme

@pytest.mark.parametrize("mode,code", [(PresetMode.PRESET_STRAIGHT.value, 0), (PresetMode.PRESET_NATURAL.value, 1)])
async def test_fan_presets(mode, code):
    fake = SimpleNamespace(_siid=2, _device=SimpleNamespace(send=Mock()), _try_command=AsyncMock(return_value=True), async_write_ha_state=Mock())
    await LANMIoTCoordinatedFan.async_set_preset_mode(fake, mode)
    assert fake._try_command.await_args.args[2:] == ("set_properties", [{"siid": 2, "piid": 3, "value": code}])
    assert fake._attr_preset_mode == mode

@pytest.mark.parametrize("pre_success", [True, False])
async def test_swing_angle(pre_success):
    desc = next(d for d in MODEL_COR_FEATURE_MAP["zhimi.aircondition.ma1"][Platform.NUMBER] if d.key == "vertical_rt")
    fake = SimpleNamespace(entity_description=desc, entity_id="number.test", _device_name="test",
                          _device=SimpleNamespace(send=Mock()), _try_command=AsyncMock(side_effect=[pre_success, True]),
                          async_write_ha_state=Mock())
    await MiioCoordinatedNumber.async_set_native_value(fake, 35.0)
    assert fake._try_command.await_args_list[0].args[2:] == ("set_vertical", ["off"])
    if pre_success:
        assert fake._try_command.await_args_list[1].args[2:] == ("set_ver_pos", [35])
        assert fake._attr_native_value == 35.0
    else:
        assert fake._try_command.await_count == 1
        fake.async_write_ha_state.assert_not_called()

def make_gateway(model, failed_stage=None):
    def check(stage, value):
        if failed_stage == stage:
            raise DeviceException("simulated query failure")
        if failed_stage == stage + "_malformed":
            return {}
        return value
    def send(cmd, _):
        return check("alarm", ["off", 42] if model == "lumi.gateway.v3" else ["off"]) if cmd == "get_prop" else check("radio", {"current_program": None, "current_progress": 0, "current_volume": 25, "current_status": "pause"})
    return SimpleNamespace(device=SimpleNamespace(send=send, ip=None),
                            gateway=SimpleNamespace(light=SimpleNamespace(rgb_status=lambda: check("last", {"is_on": True, "brightness": 80, "rgb": (1,2,3)}))),
                            ac_v3=SimpleNamespace(status=lambda: check("last", SimpleNamespace(
                                air_condition_model=b"model", led=True, power_socket="off", load_power=0, is_on=False, power="off",
                                mode=OperationMode.Cool, fan_speed=FanSpeed.Auto, swing_mode=SwingMode.Off, target_temperature=23))))
@pytest.mark.parametrize("model", ["lumi.gateway.v3", "lumi.acpartner.v3"])
@pytest.mark.parametrize("stage", ["alarm", "radio", "last", "alarm_malformed", "radio_malformed", "last_malformed"])
async def test_coordinator_failure_then_recovery(hass, model, stage):
    good = make_gateway(model)
    bad = make_gateway(model, stage)
    runner = SimpleNamespace(current=good)
    class DeviceProxy:
        def __getattr__(self, key):
            return getattr(runner.current, key)
    update = _async_update_coordinator_miio_data(hass, DeviceProxy(), model, [])
    coordinator = DataUpdateCoordinator(hass, logging.getLogger(__name__), config_entry=None, name=model, update_method=update)
    await coordinator.async_refresh()
    assert coordinator.last_update_success
    baseline = coordinator.data.copy()
    runner.current = bad
    await coordinator.async_refresh()
    assert not coordinator.last_update_success and coordinator.data == baseline
    runner.current = good
    await coordinator.async_refresh()
    assert coordinator.last_update_success and coordinator.data == baseline

@pytest.mark.parametrize("led", [True, False, None])
@pytest.mark.parametrize("fresh", [True, False])
async def test_ac_config_preserves_led(led, fresh):
    fake = SimpleNamespace(coordinator=SimpleNamespace(data={"led": led}, last_update_success=fresh),
                           _ac_model="0102", _attr_state=True, _attr_hvac_mode=HVACMode.COOL,
                           _attr_target_temperature=25, _attr_fan_mode="auto", _attr_swing_mode="off",
                           _device=SimpleNamespace(ac_v3=SimpleNamespace(send_configuration=Mock())),
                           _try_command=AsyncMock(return_value=True))
    result = await ACPartnerClimate._send_configuration(fake)
    if led is None or not fresh:
        assert not result
        fake._try_command.assert_not_called()
    else:
        assert result
        assert fake._try_command.await_args.args[-1] == (Led.On if led else Led.Off)

# Round 2: use real HA entity classes and registered model descriptions.
# No actual network/device I/O is performed.
def round2_entity(hass, model, platform, cls, data):
    from homeassistant.const import (
        CONF_MODEL, CONF_MAC, ATTR_MANUFACTURER, ATTR_SW_VERSION, ATTR_HW_VERSION,
    )
    from custom_components.xiaomi_protocol.const import CONF_USE_DEFAULT_NAME_FLAG

    entry = SimpleNamespace(
        unique_id="round2", title="Round 2 test",
        data={CONF_MODEL: model, CONF_MAC: "02:11:22:33:44:55",
              ATTR_MANUFACTURER: "Test", ATTR_SW_VERSION: "1",
              ATTR_HW_VERSION: "1", CONF_USE_DEFAULT_NAME_FLAG: False},
    )
    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), config_entry=None, name=model,
    )
    coordinator.data = data
    simulated = SimpleNamespace(send=Mock(), device=SimpleNamespace(send=Mock()))
    entity = cls(simulated, entry, "round2-entity", coordinator,
                 MODEL_COR_FEATURE_MAP[model][platform][0])
    entity.hass = hass
    entity._try_command = AsyncMock(return_value=True)
    entity.async_write_ha_state = Mock()
    return entity


@pytest.mark.parametrize("external_update", [False, True])
@pytest.mark.parametrize("attribute", ["brightness", "color"])
async def test_gateway_light_preserves_other_attribute(hass, external_update, attribute):
    from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_HS_COLOR
    from homeassistant.util.color import color_hs_to_RGB
    from miio.utils import brightness_and_color_to_int
    from custom_components.xiaomi_protocol.light import MiioGatewayCoordinatedLight

    entity = round2_entity(
        hass, "lumi.gateway.v3", Platform.LIGHT, MiioGatewayCoordinatedLight,
        {"is_on": True, "brightness": 27, "rgb": (14, 90, 183)},
    )
    expected_pct, expected_rgb = 27, (14, 90, 183)
    if external_update:
        expected_pct, expected_rgb = 63, (194, 44, 119)
        entity.coordinator.data = {
            "is_on": True, "brightness": expected_pct, "rgb": expected_rgb,
        }
        entity._handle_coordinator_update()
    if attribute == "brightness":
        expected_pct = 50
        await entity.async_turn_on(**{ATTR_BRIGHTNESS: 128})
    else:
        expected_rgb = color_hs_to_RGB(120, 100)
        await entity.async_turn_on(**{ATTR_HS_COLOR: (120, 100)})
    assert entity._try_command.await_args.args[2:] == (
        "set_rgb", [brightness_and_color_to_int(expected_pct, expected_rgb)]
    )
    assert entity._brightness_pct == expected_pct
    assert entity._rgb == expected_rgb


@pytest.mark.parametrize("off_brightness,off_rgb", [
    (0, (0, 0, 0)),  # Documented python-miio off response
    (0, (18, 102, 219)),
    (0, (220, 52, 17)),
    (83, (220, 52, 17)),  # Ignore both fields while off
])
async def test_gateway_light_keeps_last_on_color_and_brightness(hass, off_brightness, off_rgb):
    from miio.utils import brightness_and_color_to_int
    from custom_components.xiaomi_protocol.light import MiioGatewayCoordinatedLight

    entity = round2_entity(
        hass, "lumi.gateway.v3", Platform.LIGHT, MiioGatewayCoordinatedLight,
        {"is_on": True, "brightness": 37, "rgb": (18, 102, 219)},
    )
    await entity.async_turn_off()
    assert entity._try_command.await_args.args[2:] == (
        "set_rgb", [brightness_and_color_to_int(0, (18, 102, 219))]
    )
    entity.coordinator.data = {"is_on": False, "brightness": off_brightness, "rgb": off_rgb}
    # More than one off poll must not overwrite the remembered on values.
    for _ in range(2):
        entity._handle_coordinator_update()
        assert not entity.is_on
        assert entity._brightness_pct == 37
        assert entity._rgb == (18, 102, 219)
    await entity.async_turn_on()
    assert entity._try_command.await_args.args[2:] == (
        "set_rgb", [brightness_and_color_to_int(37, (18, 102, 219))]
    )
    assert entity.is_on


async def test_gateway_light_initially_off_uses_nonblack_default(hass):
    from miio.utils import brightness_and_color_to_int
    from custom_components.xiaomi_protocol.light import MiioGatewayCoordinatedLight

    entity = round2_entity(
        hass, "lumi.gateway.v3", Platform.LIGHT, MiioGatewayCoordinatedLight,
        {"is_on": False, "brightness": 0, "rgb": (0, 0, 0)},
    )
    assert not entity.is_on
    await entity.async_turn_on()
    assert entity._try_command.await_args.args[2:] == (
        "set_rgb", [brightness_and_color_to_int(100, (255, 255, 255))]
    )
    assert entity.is_on


@pytest.mark.parametrize("attribute", ["brightness", "color"])
async def test_gateway_light_partial_change_while_off(hass, attribute):
    from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_HS_COLOR
    from homeassistant.util.color import color_hs_to_RGB
    from miio.utils import brightness_and_color_to_int
    from custom_components.xiaomi_protocol.light import MiioGatewayCoordinatedLight

    entity = round2_entity(
        hass, "lumi.gateway.v3", Platform.LIGHT, MiioGatewayCoordinatedLight,
        {"is_on": True, "brightness": 37, "rgb": (18, 102, 219)},
    )
    entity.coordinator.data = {"is_on": False, "brightness": 0, "rgb": (0, 0, 0)}
    entity._handle_coordinator_update()
    if attribute == "brightness":
        expected_pct, expected_rgb = 50, (18, 102, 219)
        await entity.async_turn_on(**{ATTR_BRIGHTNESS: 128})
    else:
        expected_pct, expected_rgb = 37, color_hs_to_RGB(120, 100)
        await entity.async_turn_on(**{ATTR_HS_COLOR: (120, 100)})
    assert entity._try_command.await_args.args[2:] == (
        "set_rgb", [brightness_and_color_to_int(expected_pct, expected_rgb)]
    )
    assert entity.is_on


async def test_gateway_light_failed_write_keeps_observed_attributes(hass):
    from homeassistant.components.light import ATTR_BRIGHTNESS
    from custom_components.xiaomi_protocol.light import MiioGatewayCoordinatedLight

    entity = round2_entity(
        hass, "lumi.gateway.v3", Platform.LIGHT, MiioGatewayCoordinatedLight,
        {"is_on": True, "brightness": 42, "rgb": (10, 20, 30)},
    )
    entity._try_command.return_value = False
    await entity.async_turn_on(**{ATTR_BRIGHTNESS: 200})
    assert entity._brightness_pct == 42
    assert entity._rgb == (10, 20, 30)
    entity.async_write_ha_state.assert_not_called()


@pytest.mark.parametrize("silent,comfort,expected", [
    ("on", "off", "sleep"), ("off", "on", "comfort"),
    ("on", "on", "rest"), ("off", "off", "none"),
])
async def test_zhimi_can_cancel_advertised_preset(hass, silent, comfort, expected):
    from homeassistant.components.climate import PRESET_NONE
    from custom_components.xiaomi_protocol.climate import ZhiMiMiioAirConditioner

    entity = round2_entity(
        hass, "zhimi.aircondition.ma1", Platform.CLIMATE, ZhiMiMiioAirConditioner,
        {"power": "on", "speed_level": 3, "mode": "cooling",
         "vertical_swing": "off", "silent": silent, "comfort": comfort,
         "st_temp_dec": 265, "ptc_rt": "off", "temp_dec": 258,
         "vertical_rt": 9, "lcd_level": 1, "volume": "on", "compressor_frq": 0},
    )
    assert entity.preset_mode == expected
    assert PRESET_NONE == "none" and PRESET_NONE in entity.preset_modes
    assert "None" not in entity.preset_modes
    await entity.async_set_preset_mode(PRESET_NONE)
    assert [call.args[2:] for call in entity._try_command.await_args_list] == [
        ("set_silent", ["off"]), ("set_comfort", ["off"]),
    ]
    assert entity.preset_mode == PRESET_NONE
    entity.async_write_ha_state.assert_called_once()


@pytest.mark.parametrize("position,status,percent,closed,opening,closing", [
    (1, 0, 100, False, False, False),
    (2, 0, 0, True, False, False),
    (0, 0, 50, False, False, False),
    (0, 1, 50, False, True, False),
    (0, 2, 50, False, False, True),
    (0, 3, 50, False, False, False),
])
async def test_dryer_position_and_supported_features(hass, position, status, percent, closed, opening, closing):
    from homeassistant.components.cover import CoverEntityFeature
    from custom_components.xiaomi_protocol.cover import LANMIoTCoordinatedCover

    entity = round2_entity(
        hass, "hyd.airer.znlyj1", Platform.COVER, LANMIoTCoordinatedCover,
        {"Position": position, "Status": status},
    )
    def check():
        assert entity.current_cover_position == percent
        assert entity.is_closed is closed
        assert entity.is_opening is opening
        assert entity.is_closing is closing
        assert entity.supported_features == (
            CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP
        )
        assert not entity.supported_features & CoverEntityFeature.SET_POSITION
    check()
    entity.coordinator.data = {"Position": 2 if position != 2 else 1, "Status": 0}
    entity._handle_coordinator_update()
    entity.coordinator.data = {"Position": position, "Status": status}
    entity._handle_coordinator_update()
    check()


async def test_dryer_commands_and_direction_reversal(hass):
    from custom_components.xiaomi_protocol.cover import LANMIoTCoordinatedCover

    entity = round2_entity(
        hass, "hyd.airer.znlyj1", Platform.COVER, LANMIoTCoordinatedCover,
        {"Position": 1, "Status": 0},
    )
    await entity.async_close_cover()
    assert entity.is_closing and not entity.is_opening
    assert entity._try_command.await_args.args[2:] == (
        "set_properties", [{"siid": entity._siid, "piid": entity._piid, "value": 2}],
    )
    entity.coordinator.data = {"Position": 2, "Status": 0}
    entity._handle_coordinator_update()
    assert entity.is_closed and not entity.is_closing
    await entity.async_open_cover()
    assert entity.is_opening and not entity.is_closing
    assert entity._try_command.await_args.args[2:] == (
        "set_properties", [{"siid": entity._siid, "piid": entity._piid, "value": 1}],
    )
    await entity.async_close_cover()
    assert entity.is_closing and not entity.is_opening
    await entity.async_stop_cover()
    assert not entity.is_closing and not entity.is_opening
    assert entity._try_command.await_args.args[2:] == (
        "set_properties", [{"siid": entity._siid, "piid": entity._piid, "value": 0}],
    )
