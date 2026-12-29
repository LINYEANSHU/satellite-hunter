<div align="center">

# Satellite Hunter · 卫星猎手

**实时 3D 卫星轨道追踪、SGP4 过境预报、模拟地面站测控与 IQ 信号实验室 — Three.js + FastAPI + Skyfield**

[![Windows v1.1.0](https://img.shields.io/badge/Windows_x64-v1.1.0_便携版-0078d4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/LINYEANSHU/satellite-hunter/releases/tag/windows-v1.1.0)
[![CI](https://img.shields.io/github/actions/workflow/status/LINYEANSHU/satellite-hunter/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/ci.yml)
[![Desktop CI](https://img.shields.io/github/actions/workflow/status/LINYEANSHU/satellite-hunter/windows-desktop.yml?branch=main&style=for-the-badge&label=Desktop_CI)](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/windows-desktop.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](LICENSE)

**简体中文** · [English](README.en.md) · [版本发布](https://github.com/LINYEANSHU/satellite-hunter/releases) · [下载 Windows x64 v1.1.0](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)

<br />

<img src="assets/readme/hero.svg" alt="Satellite Hunter 地面站模拟：北京站 ISS 过境曲线，最高仰角 49.6°" width="100%" />

<br />

**[⬇ 下载 Windows x64 便携版 v1.1.0](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)** &nbsp;·&nbsp; **[⚡ 源码一键启动](#方式二从源码运行)** &nbsp;·&nbsp; **[📖 玩法与自动调度](docs/gameplay.md)**

</div>

---

> [!TIP]
> **`v1.1.0` 更新亮点：** 完整内置离线公开轨道星历目录（52 颗气象 + 154 颗业余无线电 + 20 条空间站记录）与多源故障转移、加速 SGP4 多日过境峰值预报、优化 3D 地球卫星点选与轨道即时重绘、搜索快捷键（`Enter` 立即查找 / `Esc` 清空）、低仰角捕获任务与断点恢复，以及同步更新的 **Windows x64 `v1.1.0` 免安装桌面版**！

## ✨ 核心亮点

| 特性 | 实际体验 |
| --- | --- |
| **本机 SGP4 精准过境预报** | 在地球任意城市建站，基于公开轨道根数（TLE/OMM）本地计算未来 48 小时过境起止时刻（AOS / LOS）、时长与最高仰角。 |
| **全离线星历目录 + 多源容灾** | 内置气象、业余无线电与空间站种子星历，设置 `SH_ORBIT_OFFLINE=true` 可彻底离线运行；联网时支持多公开源容灾刷新。 |
| **实时 3D 轨道与链路仿真** | Three.js 实时地球仪追踪数百颗卫星，模拟接收链路预算（`SIMULATED_RF`）、信噪比、多普勒频移与数据采集量，支持天线与接收机升级。 |
| **真实 IQ 录波信号实验室** | 在「信号实验室」直接导入真实 IQ 录波文件，查看时域波形、频谱与瀑布图，并支持对接外部 [SatDump](docs/satdump.md) 解码链路。 |
| **开箱即用的便携桌面版** | **Windows x64 `v1.1.0`** 内置完整前端、FastAPI 后端与 Python 3.13 运行时，解压即玩，无需配置任何环境。 |

---

## 🛰️ 60 秒第一趟过境：8 分 22 秒能收多少数据？

1. **选址建站：** 进入存档，在「轨道探索」点击「选址建站」并在地球上点选你的城市（首站免费，自带鞭状天线与入门接收机，默认 5° 仰角门限）。
2. **锁定空间站：** 在「空间站」分组搜索 `25544`（按 `Enter` 立即搜索），选中 **ISS (ZARYA)** 查看未来 48 小时过境表。
3. **预约并启动任务：** 点击「建立接收任务」，切到「任务控制」点击「启动」，可快进至过境窗口前再调回 `1×` / `10×`。
4. **追踪信号：** 卫星跃过地平线（AOS）后实时观察信噪比、多普勒频移与累计数据量，待过境结束（LOS）复盘并升级装备挑战更高吞吐。

---

## 📦 快速开始

### 方式一：下载 Windows x64 免安装便携版（`v1.1.0`）

1. 下载 **[satellite-hunter-windows-x64.zip（`windows-v1.1.0`）](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)**。
2. 完整解压整个文件夹，双击 **`Satellite Hunter.exe`** 即可启动。

### 方式二：从源码运行

需要 Python 3.11+（`python`）、Node.js 20+ 与支持 WebGL 的现代浏览器：

- **Windows：** 运行或双击 `scripts\dev.bat`
- **Git Bash / Linux / macOS：** 运行 `bash scripts/dev.sh`

启动后打开 **http://localhost:5273**（同时启动本地 API 文档 **http://localhost:8000/docs**）。存档、轨道缓存与录波默认保存在 `backend/data/`。

---

## 🖼️ 界面预览

<details>
<summary>展开查看 Windows 桌面版、浏览器桌面端与移动端界面</summary>

<br />

**Windows 桌面版 — 3D 轨道探索与星历目录**

![Satellite Hunter Windows 桌面版](assets/readme/windows-desktop.webp)

**浏览器桌面端 — 主菜单与地面站存档**

![Satellite Hunter 浏览器界面](assets/readme/current-desktop.png)

**移动端视图**

<img src="assets/readme/current-mobile.png" width="390" alt="Satellite Hunter 移动端界面" />

</details>

---

## 🧪 开发、测试与桌面打包

<details>
<summary>展开查看后端 pytest、过境性能基准、前端构建与 Windows 打包命令</summary>

后端（先激活虚拟环境 `.\backend\.venv\Scripts\Activate.ps1` 或 `source backend/.venv/bin/activate`）：

```bash
cd backend
python -m pip install -r requirements-test.txt
python -m pytest -q
python tests/benchmark_passes.py 7b3b134
```

前端：

```bash
cd frontend
npm ci
npm run test
npm run build
```

Windows x64 便携打包（需 Node.js 24+ 与 `uv`，产物输出至 `desktop/dist/`）：

```bash
node desktop/build.cjs
```

</details>

**延伸文档：** [架构设计](docs/architecture.md) · [API 文档](docs/api.md) · [轨道数据](docs/orbit-data.md) · [公开星历目录](docs/public-orbital-catalogs.md) · [SatDump 对接](docs/satdump.md) · [已知限制](docs/known-issues.md)

---

## 贡献者

- [LINYEANSHU](https://github.com/LINYEANSHU)

## 许可与数据声明

代码采用 [MIT](LICENSE) © 2026 LINYEANSHU。[SatNOGS 数据快照](backend/app/data/orbit_seed/SATNOGS-DATA.md) 采用 CC BY-SA 4.0；独立运行的 SatDump 采用 GPL-3.0。其余素材与第三方许可详见 [docs/licenses.md](docs/licenses.md)。
