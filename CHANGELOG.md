# Changelog

All notable changes to **Xiaomi Protocol** are documented in this file.

## [2026.12.24] - 2026-12-24
### Added
- Initial public HACS- and `hassfest`-compliant release of **Xiaomi Protocol** for Home Assistant.
- Unified local-polling `DataUpdateCoordinator` integration supporting 25+ Xiaomi `miio` and `MIoT` devices across `switch`, `sensor`, `binary_sensor`, `light`, `climate`, `fan`, `vacuum`, `cover`, `number`, `select`, `button`, `text`, `media_player`, and `alarm_control_panel` platforms.
- Lightweight 1-second async ICMP ping pre-check and silent offline handling for powered-off devices (logs only offline/recovery edge transitions and auto-recovers within 10 seconds when powered back on).
- Full `Platform.VACUUM` support and cleaning statistics sensors (`current_clean_area`, `current_clean_duration`, `last_clean_start`, `last_clean_end`, `last_clean_duration`, `last_clean_area`) for `roborock.vacuum.a23` and `rockrobo.vacuum.v1`.
- UI Config Flow with DHCP discovery, bilingual translations (`en` / `zh-Hans`), and secondary external temperature/humidity sensor & heating configuration for `lumi.acpartner.v3`.
- Custom Mijia-green brand assets (`icon.png`, `icon@2x.png`, `logo.png`, `logo@2x.png`, `dark_logo.png`, `dark_logo@2x.png`) under `custom_components/xiaomi_protocol/brand/`.
- Automated GitHub Actions validation (`Hassfest` + `HACS`) and structured GitHub Issue Templates.
