<div align="center">

# Satellite Hunter · 3D Orbital Tracker & Ground Station Simulator

**Real-Time SGP4 Pass Predictor, Interactive 3D Earth Globe, Simulated RF Operations & IQ Signal Lab — Three.js + FastAPI + Skyfield**

[![Windows v1.1.0](https://img.shields.io/badge/Windows_x64-v1.1.0_Portable-0078d4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/LINYEANSHU/satellite-hunter/releases/tag/windows-v1.1.0)
[![CI](https://img.shields.io/github/actions/workflow/status/LINYEANSHU/satellite-hunter/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/ci.yml)
[![Desktop CI](https://img.shields.io/github/actions/workflow/status/LINYEANSHU/satellite-hunter/windows-desktop.yml?branch=main&style=for-the-badge&label=Desktop_CI)](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/windows-desktop.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](LICENSE)

[简体中文](README.md) · **English** · [Releases](https://github.com/LINYEANSHU/satellite-hunter/releases) · [Windows Desktop v1.1.0](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)

<br />

<img src="assets/readme/hero-en.svg" alt="Satellite Hunter ground station simulator — ISS pass over Beijing peaking at 49.6 degrees elevation" width="100%" />

<br />

**[⬇ Download Windows x64 Portable v1.1.0](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)** &nbsp;·&nbsp; **[⚡ Run From Source](#option-2--run-from-source)** &nbsp;·&nbsp; **[📖 Gameplay Guide](docs/gameplay.md)**

</div>

---

> [!TIP]
> **What's New in `v1.1.0`:** Bundled offline public orbital catalogs (52 weather + 154 amateur radio + 20 space station records) with multi-provider failover, accelerated SGP4 multi-day pass prediction, crisp 3D satellite picking & instant orbit redraws, fast search shortcuts (`Enter` search / `Esc` clear), low-angle capture missions & saved operation resume, and an updated portable **Windows x64 `v1.1.0`** desktop release!

## ✨ Highlights

| Capability | What You Get |
| --- | --- |
| **Local SGP4 Pass Prediction** | Place a ground station anywhere on Earth and compute accurate 48-hour pass windows (AOS, LOS, duration & peak elevation) locally via SGP4/Skyfield. |
| **Offline-Ready Orbital Catalogs** | Ships bundled weather, amateur radio, and space station elements (`SH_ORBIT_OFFLINE=true` works completely offline) plus resilient multi-source online refresh. |
| **3D Globe & Simulated RF Operations** | Track live orbits in Three.js, schedule captures, monitor SNR, Doppler shift, and data yield (`SIMULATED_RF`), and upgrade antennas and receivers. |
| **Real IQ Recording Signal Lab** | Import real IQ recordings into **Signal Lab** to inspect time-domain waveforms, spectra, and waterfalls, with optional external [SatDump](docs/satdump.md) decoding integration. |
| **All-in-One Portable Desktop Build** | **Windows x64 `v1.1.0`** bundles the Electron shell, React/Three.js frontend, FastAPI backend, and embedded Python 3.13 runtime — extract and launch with zero setup. |

---

## 🛰️ Your First Pass (60 Seconds): What Can You Capture in 8m 22s?

1. **Place a Station:** Open a save, click **Place station** in Orbit Explorer, and click your city on the globe (your first station is free with a whip antenna and starter receiver, 5° minimum elevation).
2. **Track the ISS:** Search `25544` under **Space Stations** (`Enter` searches immediately) and select **ISS (ZARYA)** to inspect its next 48 hours of passes.
3. **Schedule & Launch:** Click **Create capture task**, switch to **Mission Control**, and hit **Start** (fast-forward until just before AOS, then drop back to `1×` / `10×`).
4. **Watch the Link:** Follow SNR, Doppler shift, and captured megabytes from AOS to LOS, then upgrade antennas for higher-yield passes.

---

## 📦 Quick Start

### Option 1 — Portable Windows x64 Desktop (`v1.1.0`)

1. Download **[satellite-hunter-windows-x64.zip (`windows-v1.1.0`)](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.1.0/satellite-hunter-windows-x64.zip)**.
2. Extract the entire archive and double-click **`Satellite Hunter.exe`**.

### Option 2 — Run From Source

Requires Python 3.11+ (`python`), Node.js 20+, and a WebGL browser:

- **Windows:** Run or double-click `scripts\dev.bat`
- **Git Bash / Linux / macOS:** Run `bash scripts/dev.sh`

Open **http://localhost:5273** (local FastAPI docs at **http://localhost:8000/docs**). Saves, cached elements, and recordings are stored under `backend/data/`.

---

## 🖼️ Interface Gallery

<details>
<summary>Expand Windows desktop, browser, and mobile screenshots</summary>

<br />

**Windows Desktop App — 3D Orbit Explorer & Catalog**

![Satellite Hunter Windows desktop app](assets/readme/windows-desktop.webp)

**Browser Desktop View — Main Menu & Saved Stations**

![Satellite Hunter browser view](assets/readme/current-desktop.png)

**Mobile Layout**

<img src="assets/readme/current-mobile.png" width="390" alt="Satellite Hunter mobile view" />

</details>

---

## 🧪 Development, Tests & Packaging

<details>
<summary>Expand backend pytest, pass benchmark, frontend build, and Windows packaging commands</summary>

Backend (activate `.\backend\.venv\Scripts\Activate.ps1` or `source backend/.venv/bin/activate`):

```bash
cd backend
python -m pip install -r requirements-test.txt
python -m pytest -q
python tests/benchmark_passes.py 7b3b134
```

Frontend:

```bash
cd frontend
npm ci
npm run test
npm run build
```

Windows x64 portable build (requires Node.js 24+ and `uv`, outputs to `desktop/dist/`):

```bash
node desktop/build.cjs
```

</details>

**Documentation:** [Architecture](docs/architecture.md) · [API](docs/api.md) · [Orbit Data](docs/orbit-data.md) · [Public Orbital Catalogs](docs/public-orbital-catalogs.md) · [SatDump Setup](docs/satdump.md) · [Known Limits](docs/known-issues.md)

---

## Contributors

- [LINYEANSHU](https://github.com/LINYEANSHU)

## License & Data Notices

Code is licensed under [MIT](LICENSE) © 2026 LINYEANSHU. [SatNOGS data snapshots](backend/app/data/orbit_seed/SATNOGS-DATA.md) are licensed under CC BY-SA 4.0; standalone SatDump is licensed under GPL-3.0. See [docs/licenses.md](docs/licenses.md) for full third-party credits.
