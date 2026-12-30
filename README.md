# Xiaomi Protocol

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/xiaomi_protocol/brand/dark_logo.png">
  <img alt="Xiaomi Protocol — LAN" src="custom_components/xiaomi_protocol/brand/logo.png" width="400">
</picture>

**LAN-only: direct local control for Xiaomi and Mi Home devices.**

English | [简体中文](README.zh-CN.md)

[![Marketplace – default catalog](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg)](https://github.com/hacs/default/pull/17097) [![Validate](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml/badge.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml) [![Regression tests](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml/badge.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml) [![Release](https://img.shields.io/github/release/vaughan-zeng/xiaomi_protocol.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/releases) [![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration)

Xiaomi Protocol is an independent Home Assistant community integration for supported Xiaomi and Mi Home devices that communicate directly over your local IP network using the **miio** or **MIoT** protocol. Read device states, control supported functions, and build automations without relying on the Xiaomi cloud in everyday operation.

Our focus is not the largest possible device catalog, but reliable, device-specific local control. New models and features must be verified against actual LAN communication; a cloud-only fallback is outside our design.

## Why Xiaomi Protocol?

- **Local by design.** Home Assistant sends supported requests directly to your device's IP address using its own access token; no Xiaomi account sign-in is required inside this integration.
- **Device-specific behavior.** Exact model profiles expose relevant entities, rather than assuming that every Mi Home device or advertised capability is compatible.
- **Coordinated polling.** Shared, model-aware polling updates related entities and handles powered-off devices and recovery without unnecessary repeated error logs.
- **Simple setup.** Add a device in the Home Assistant UI using its IP address and token, or accept a compatible DHCP discovery.

This integration complements other Xiaomi integrations rather than attempting to cover the entire Mi Home ecosystem. Devices that only work through a vendor cloud, Bluetooth/BLE Mesh, or proprietary video services are outside the current scope. You may use other integrations for them.

## Installation

### Recommended: Marketplace or HACS

This project is included in the [default catalog](https://github.com/hacs/default/pull/17097).

- Home Assistant **2026.11 and later**: open **Settings → Marketplace**, search for **Xiaomi Protocol**, and install the integration. [Open the repository in Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration).
- Older Home Assistant versions with HACS: open **HACS**, search for **Xiaomi Protocol**, and download it. [Open the repository in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration).

Follow any restart prompt. If a newly listed repository is not yet searchable, allow time for the catalog to synchronize; HACS/Marketplace refreshes its catalog periodically. A custom-repository link is only a fallback if needed, not the normal installation procedure.

### Manual installation

Download a stable [GitHub release](https://github.com/vaughan-zeng/xiaomi_protocol/releases). Copy its `custom_components/xiaomi_protocol` directory into your Home Assistant configuration's `custom_components/` folder. Restart Home Assistant.

For updates, use your Marketplace/HACS update entity or install a matching stable release manually. Back up your Home Assistant configuration before upgrades.

## Configure a device

You need:
- A supported **exact model ID** (see below), powered on and reachable from your Home Assistant host on your local network.
- Its local **IP address** (a DHCP reservation is recommended).
- Its device **access token**, exactly 32 hexadecimal characters. Follow the [Home Assistant token guide](https://www.home-assistant.io/integrations/xiaomi_miio/#retrieving-the-access-token). An account login may be needed to retrieve the token initially; that is different from ongoing cloud control. Do not share the token.

1. In Home Assistant, open **Settings → Devices & services → Add integration**.
2. Search for **Xiaomi Protocol**, or select a discovered device.
3. Enter the device IP and token, and optionally a display name.
4. For `lumi.acpartner.v3`, optionally select temperature/humidity entities for climate display and configure heating support. This does not make an external sensor control the device.
5. Review the available entities and enable only the ones you need.

## Supported devices

The table covers the **25 exact model IDs** registered in the current release. Capabilities are a concise summary of the implemented entity descriptions, not a promise that every firmware or every Mi Home app feature is supported. Some configuration/diagnostic entities may be disabled by default. Models not listed are not currently supported by Xiaomi Protocol, even if a similar product name appears.

| Category | Exact device model | Protocol | Main implemented capabilities |
| --- | --- | --- | --- |
| Plugs | `chuangmi.plug.m1` | miio | Outlet, indicator LED, device temperature |
| Plugs | `chuangmi.plug.v3` | miio | Outlet, USB, LED, temperature, load power |
| Plugs | `cuco.plug.cp1` | MIoT | Outlet on/off |
| Plugs | `cuco.plug.cp2` | MIoT | Outlet, LED, energy, voltage, current, power |
| Plugs | `cuco.plug.co3d` | MIoT | Wall outlet, energy measurements, child lock, LED, power-on settings, alerts |
| Plugs | `cuco.plug.cp5d` | MIoT | Main switch, four outlets, USB, child lock, LED settings |
| Plugs | `iot.plug.jdls1` | MIoT | Wall outlet, energy measurements, child lock, LED, power-on settings |
| Climate | `lumi.acpartner.v3` | miio | Climate, socket, load power, alarm and radio; optional external sensor display |
| Climate | `zhimi.aircondition.ma1` | miio | Climate, modes, fan, swing, timers and diagnostic readings |
| Climate | `dmaker.fan.p10` | MIoT | Fan speed/mode, oscillation, delay, child lock, LED and sound |
| Lighting | `yeelink.bhf_light.v1` | miio | Main/night light, ventilation/drying modes, warm air, temperature/humidity |
| Lighting | `yeelink.light.panel1` | miio | Main/night light, moonlight status and light timer |
| Kitchen | `chunmi.cooker.k1pro1` | miio | Cooking status, program, phase, remaining time, temperature and faults (monitoring) |
| Kitchen | `chunmi.juicer.a1` | miio | Program, phase, temperature, motor data, time, lid/container and faults (monitoring) |
| Kitchen | `viomi.dishwasher.m02` | miio | Wash programs, pause/resume, cycle stage, time, temperature, door and faults |
| Kitchen | `minij.washer.v20` | MIoT | Power, wash settings, start/pause, status, remaining time and faults |
| Kitchen | `viomi.washer.u2` | miio | Power, child lock, wash/dry status, program, cycle data and faults |
| Kitchen | `yunmi.waterpuri.lx5` | miio | Purified-water TDS, water temperature and error code |
| Cleaning robots | `roborock.vacuum.a23` | miio | Vacuum, battery, cleaning history, consumables, tank/mop status |
| Cleaning robots | `rockrobo.vacuum.v1` | miio | Vacuum, battery, cleaning history and consumables |
| Home appliances | `hyd.airer.znlyj1` | MIoT | Raise/lower/stop, position status, light and faults |
| Home appliances | `uvfive.s_lamp.slmap2` | MIoT | Switch, child lock/radar, timer, status and faults |
| Home appliances | `uvfive.steriliser.tiger` | MIoT | Sterilization modes, duration, stage, time, child lock and alarm |
| Home appliances | `dayang.mosq.qqtq4` | MIoT | Switch, light, timer mode |
| Gateway | `lumi.gateway.v3` | miio | Illuminance, RGB light, alarm and radio |

**Important:** The existing gateway and AC Partner radio functions support their documented station controls. Arbitrary audio playback/TTS is not provided. Heated appliances, UV equipment and moving mechanisms must retain normal hardware interlocks and safe operating limits; never use automation to bypass those protections.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Device not discovered | Add it manually with its current LAN IP. Check the exact model, power, VLAN/firewall rules, network isolation and local reachability. |
| Wrong token or connection error | Verify 32 hexadecimal characters, the device's current IP and token. Re-pairing can change the token. |
| Unsupported model | Check the exact device identifier, not the product's marketing name. Use the new-device request form below. |
| Device temporarily unavailable | Check power and LAN reachability (including ICMP if permitted); give the coordinator time to recover. Recovery depends on device/network behavior. |
| Missing controls | The model profile may expose only some app functions; check disabled entities, firmware and compatibility table. |
| Duplicate entities | If another integration already manages this device, avoid duplicate control automations; migrate only when you have verified the replacement. |

## Help improve Xiaomi Protocol

Have a compatible model that is missing? [Request device support](https://github.com/vaughan-zeng/xiaomi_protocol/issues/new?template=device_request.yml). Report unexpected behavior using the [bug report form](https://github.com/vaughan-zeng/xiaomi_protocol/issues/new?template=bug_report.yml).

Include the exact model, firmware, Home Assistant version, integration version, expected behavior and sanitized logs, plus a [MIoT specification](https://home.miot-spec.com/) link when available. Reports of actual LAN operation are particularly useful. **Never post device tokens, account credentials, serial numbers or private network details.**

We aim to expand both the range of device families and the depth of supported features while keeping local control and reliability as the acceptance criteria. New models are verified separately rather than assumed compatible. The [regression workflow](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml) exercises Home Assistant with simulated hardware; it does not replace physical device testing.

## Project information

- [Release notes](CHANGELOG.md) · [Releases](https://github.com/vaughan-zeng/xiaomi_protocol/releases) · [Issues](https://github.com/vaughan-zeng/xiaomi_protocol/issues)
- Built using [python-miio](https://github.com/rytilahti/python-miio) and the Home Assistant integration framework.
- Licensed under the [Apache License 2.0](LICENSE).

This is an independent community project, not an official Xiaomi or Home Assistant Core integration, and is not endorsed by Xiaomi. Marketplace/HACS catalog inclusion is not hardware certification.
