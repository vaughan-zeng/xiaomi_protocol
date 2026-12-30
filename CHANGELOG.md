# Changelog

All notable changes to **Xiaomi Protocol** are documented in this file.

## [2026.12.30.2] - 2026-12-30
### Changed
- Refresh the brand assets with a clear LAN badge and light/dark wordmarks.
- Provide complete English and Simplified Chinese README files, emphasizing direct LAN-only control, 25 exact supported models, installation, token safety and project scope.
- Document default Marketplace/HACS catalog inclusion and the catalog synchronization delay.
- No changes to device behavior, protocols or supported models.

## [2026.12.30.1] - 2026-12-30
### Fixed
- Preserve the gateway light's last on-state color and brightness across off-state polls, including the documented all-zero response, so a plain turn-on restores the light instead of sending black.

## [2026.12.30] - 2026-12-30
### Fixed
- Preserve the gateway light's current color and brightness when changing only one attribute; retain the last nonzero brightness when turned off.
- Expose the canonical Home Assistant `none` preset for the ZhiMi air conditioner so both sleep and comfort can be disabled.
- Correct the clothes dryer cover's open/closed state, including initial and intermediate positions, and advertise only open, close and stop controls.

## [2026.12.29] - 2026-12-29
### Fixed
- Move gateway radio favorites pagination off the event loop and handle empty favorites safely.
- Omit token fragments from logs, mask token input, validate its length, and allow manual and DHCP setup to retry with corrected input.
- Correct fan preset writes, swing-angle pre-command handling, partial gateway/AC Partner fetch failures, and preservation of the current AC Partner LED state.

### Changed
- Remove the unimplemented arbitrary-media/TTS playback capability and its unused FFmpeg dependency; retain radio playback, source selection, volume and station controls.
- Correct the supported-device list: CP5D remains supported; CP5 has not been validated for setup.

## [2026.12.24] - 2026-12-24
### Added
- Initial public HACS- and `hassfest`-compliant release of **Xiaomi Protocol** for Home Assistant.
- Unified local-polling `DataUpdateCoordinator` integration supporting 25+ Xiaomi `miio` and `MIoT` devices across `switch`, `sensor`, `binary_sensor`, `light`, `climate`, `fan`, `vacuum`, `cover`, `number`, `select`, `button`, `text`, `media_player`, and `alarm_control_panel` platforms.
- Lightweight 1-second async ICMP ping pre-check and silent offline handling for powered-off devices (logs only offline/recovery edge transitions and auto-recovers within 10 seconds when powered back on).
- Full `Platform.VACUUM` support and cleaning statistics sensors (`current_clean_area`, `current_clean_duration`, `last_clean_start`, `last_clean_end`, `last_clean_duration`, `last_clean_area`) for `roborock.vacuum.a23` and `rockrobo.vacuum.v1`.
- UI Config Flow with DHCP discovery, bilingual translations (`en` / `zh-Hans`), and secondary external temperature/humidity sensor & heating configuration for `lumi.acpartner.v3`.
- Custom Mijia-green brand assets (`icon.png`, `icon@2x.png`, `logo.png`, `logo@2x.png`, `dark_logo.png`, `dark_logo@2x.png`) under `custom_components/xiaomi_protocol/brand/`.
- Automated GitHub Actions validation (`Hassfest` + `HACS`) and structured GitHub Issue Templates.
