# Xiaomi Protocol

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/xiaomi_protocol/brand/dark_logo.png">
  <img alt="Xiaomi Protocol — LAN" src="custom_components/xiaomi_protocol/brand/logo.png" width="400">
</picture>

**专注 LAN：小米／米家设备的局域网直连控制。**

[English](README.md) | 简体中文

[![Marketplace – default catalog](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg)](https://github.com/hacs/default/pull/17097) [![Validate](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml/badge.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml) [![Regression tests](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml/badge.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml) [![Release](https://img.shields.io/github/release/vaughan-zeng/xiaomi_protocol.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/releases) [![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

[![在 Home Assistant Marketplace 中打开](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration)

Xiaomi Protocol 是独立的 Home Assistant 社区集成，专注于通过 **miio** 或 **MIoT** 协议，在本地 IP 网络中直接连接受支持的小米及米家设备，实现状态读取、功能控制和自动化，日常运行不依赖小米云服务。

我们的目标不是追求最多型号，而是把每个已支持型号的局域网直连控制做深、做可靠。新增型号及功能必须验证真实局域网通信，不以云端转发作为备用控制通道。

## 为什么选择 Xiaomi Protocol？

- **局域网直连。** Home Assistant 使用设备自己的访问 Token，直接向设备的局域网 IP 地址发送受支持的请求；该集成自身无需登录米家账号。
- **精确型号适配。** 按设备型号及实际功能配置实体，不把所有米家设备或米家 App 中显示的功能默认视为兼容。
- **协调式状态采集。** 按型号共享轮询、更新相关实体，处理断电离线和恢复，减少重复报错。
- **简便配置。** 通过 Home Assistant 的 UI 输入设备 IP、Token，也可以从符合条件的 DHCP 发现入口添加。

本组件作为其他小米设备集成的补充，不追求覆盖全部米家生态。仅支持厂商云端、蓝牙／BLE Mesh 或专有视频服务的设备，不属于当前范围，可由其他集成接入。

## 安装方式

### 推荐：Marketplace 或 HACS

本项目已被[默认仓库目录](https://github.com/hacs/default/pull/17097)收录。

- Home Assistant **2026.11 及以后版本**：打开 **设置 → Marketplace**，搜索 **Xiaomi Protocol** 并安装。[直接在 Marketplace 打开](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration)。
- 使用 HACS 的较早 Home Assistant 版本：打开 **HACS**，搜索 **Xiaomi Protocol** 并下载。[直接在 HACS 打开](https://my.home-assistant.io/redirect/hacs_repository/?owner=vaughan-zeng&repository=xiaomi_protocol&category=integration)。

按提示完成重启（如需要）。新收录的仓库可能要等待目录同步后才可搜索；Marketplace/HACS 会定期刷新目录。手动添加自定义仓库只作为备用方式，不再是正常安装步骤。

### 手动安装

从 [GitHub Releases](https://github.com/vaughan-zeng/xiaomi_protocol/releases) 下载稳定版本，将其中的 `custom_components/xiaomi_protocol` 目录复制到 Home Assistant 配置目录的 `custom_components/` 下，重启 Home Assistant。

升级时通过 Marketplace/HACS 的更新实体，或手动安装对应的稳定版本；升级前建议备份 Home Assistant 的配置。

## 添加及配置设备

准备：
- 一台**精确型号受支持**的设备（详见下表），通电并能从 Home Assistant 主机局域网访问。
- 本地 **IP 地址**（建议通过路由器 DHCP 地址保留保持固定）。
- 设备 **访问 Token**，恰好 32 位十六进制字符。参见 [Home Assistant Token 获取指南](https://www.home-assistant.io/integrations/xiaomi_miio/#retrieving-the-access-token)。首次获取 Token 可能需登录米家账号，但这不同于日常依赖云端控制。请勿分享 Token。

1. 在 Home Assistant 打开 **设置 → 设备与服务 → 添加集成**。
2. 搜索 **Xiaomi Protocol**，或接受自动发现的兼容设备。
3. 输入当前 IP、Token，按需指定显示名称。
4. 对 `lumi.acpartner.v3` 空调伴侣，可按需绑定温湿度传感器实体用于空调界面显示，并设置是否支持制热。这不表示该传感器会直接控制设备。
5. 检查实体列表，按需启用可用实体。

## 兼容设备

以下为当前发布版本已注册的 **25 个精确型号**。功能栏概括现有实体定义，不代表所有固件或米家 App 的所有功能均已支持。部分设置及诊断实体可能默认禁用。即使商品名类似，未列出的精确型号也暂不属于本组件正式支持范围。

| 类别 | 精确型号 | 协议 | 已实现的主要功能 |
| --- | --- | --- | --- |
| 插座与排插 | `chuangmi.plug.m1` | miio | 插座开关、指示灯、设备温度 |
| 插座与排插 | `chuangmi.plug.v3` | miio | 插座与 USB 开关、指示灯、温度、负载功率 |
| 插座与排插 | `cuco.plug.cp1` | MIoT | 插座开关 |
| 插座与排插 | `cuco.plug.cp2` | MIoT | 插座开关、指示灯、电量、电压、电流、功率 |
| 插座与排插 | `cuco.plug.co3d` | MIoT | 墙插、电能计量、童锁、指示灯、断电恢复设置、异常状态 |
| 插座与排插 | `cuco.plug.cp5d` | MIoT | 总开关、四路插孔、USB、童锁、指示灯设置 |
| 插座与排插 | `iot.plug.jdls1` | MIoT | 墙插、电能计量、童锁、指示灯、断电恢复设置 |
| 空调与风扇 | `lumi.acpartner.v3` | miio | 空调控制、插座、负载功率、警报、电台；可关联外部传感器显示 |
| 空调与风扇 | `zhimi.aircondition.ma1` | miio | 空调控制、模式、风速、摆风、定时、诊断数据 |
| 空调与风扇 | `dmaker.fan.p10` | MIoT | 风速及模式、摇头、延时、童锁、指示灯、提示音 |
| 照明与浴霸 | `yeelink.bhf_light.v1` | miio | 主灯/夜灯、换气/干燥模式、暖风、温湿度 |
| 照明与浴霸 | `yeelink.light.panel1` | miio | 主灯/夜灯、月光灯状态、照明定时 |
| 厨房与家电 | `chunmi.cooker.k1pro1` | miio | 烹饪状态、程序、阶段、剩余时间、温度及故障（监测为主） |
| 厨房与家电 | `chunmi.juicer.a1` | miio | 程序、阶段、温度、电机数据、时间、盖及容器状态和故障（监测为主） |
| 厨房与家电 | `viomi.dishwasher.m02` | miio | 洗涤程序、暂停/继续、阶段、时间、温度、门状态及故障 |
| 厨房与家电 | `minij.washer.v20` | MIoT | 电源、洗涤设置、启动/暂停、状态、剩余时间及故障 |
| 厨房与家电 | `viomi.washer.u2` | miio | 电源、童锁、洗烘状态、程序、过程数据及故障 |
| 厨房与家电 | `yunmi.waterpuri.lx5` | miio | 净水 TDS、水温、故障码 |
| 清洁机器人 | `roborock.vacuum.a23` | miio | 扫地机控制、电池、清洁记录、耗材、水箱及拖布状态 |
| 清洁机器人 | `rockrobo.vacuum.v1` | miio | 扫地机控制、电池、清洁记录、耗材 |
| 家居设备 | `hyd.airer.znlyj1` | MIoT | 升降/停止、位置状态、照明及故障 |
| 家居设备 | `uvfive.s_lamp.slmap2` | MIoT | 开关、童锁/雷达、定时、状态及故障 |
| 家居设备 | `uvfive.steriliser.tiger` | MIoT | 杀菌模式、时长、阶段、时间、童锁及提示音 |
| 家居设备 | `dayang.mosq.qqtq4` | MIoT | 开关、灯光、定时模式 |
| 网关 | `lumi.gateway.v3` | miio | 照度、RGB 灯、警报、电台 |

**提示：** 网关及空调伴侣目前支持其已实现的电台控制，不提供任意音频播放／TTS。涉及加热、紫外消毒及运动机构的设备，应保持正常硬件联锁和安全限制，不使用自动化绕过保护。

## 常见问题与排查

| 问题 | 检查方法 |
| --- | --- |
| 无法自动发现 | 用当前局域网 IP 手动添加；核对精确型号、供电、VLAN／防火墙、网络隔离及本地连通性。 |
| Token 错误或无法连接 | 确认 32 位十六进制、设备最新 IP 和 Token；重新配网可能导致 Token 变化。 |
| 型号不受支持 | 核对准确设备标识而非商品名称；通过下面的新型号支持表单反馈。 |
| 设备暂时不可用 | 核对供电与局域网连通（网络允许时包括 ICMP），等待协调器恢复；恢复时间取决于设备和网络情况。 |
| 部分功能未出现 | 可能是当前配置仅实现部分米家 App 功能；检查默认禁用实体、固件及兼容表。 |
| 出现重复实体 | 如其他集成已管理同一设备，避免建立重复控制自动化；确认替代功能后再迁移。 |

## 参与项目

有暂未支持的可局域网直连设备？请[申请新型号支持](https://github.com/vaughan-zeng/xiaomi_protocol/issues/new?template=device_request.yml)。遇到异常行为，请使用 [Bug 反馈表单](https://github.com/vaughan-zeng/xiaomi_protocol/issues/new?template=bug_report.yml)。

提供准确型号、固件版本、HA 版本、组件版本、预期行为、脱敏日志，以及可找到的 [MIoT 技术规格](https://home.miot-spec.com/)链接。真实局域网通信的验证证据尤其有帮助。**请勿公开设备 Token、账号凭据、序列号及私人网络信息。**

项目坚持两条发展方向：横向扩展支持型号，纵向深化单型号功能；以局域网直连及可靠性作为验收标准。新增型号需要独立验证，不默认相似型号全部兼容。[回归测试流程](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/regression.yaml)以模拟设备运行 Home Assistant 测试，不能代替真实硬件验收。

## 项目信息

- [更新记录](CHANGELOG.md) · [发布版本](https://github.com/vaughan-zeng/xiaomi_protocol/releases) · [问题反馈](https://github.com/vaughan-zeng/xiaomi_protocol/issues)
- 基于 [python-miio](https://github.com/rytilahti/python-miio) 和 Home Assistant 集成框架。
- 采用 [Apache License 2.0](LICENSE) 开源许可证。

本项目为独立社区集成，非小米官方或 Home Assistant Core 集成，未获小米官方背书。Marketplace/HACS 收录不等同于设备硬件认证。
