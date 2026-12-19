[简体中文](README.md) · **English**　|　[Run from source](#run-from-source) · [Windows x64 legacy ZIP](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.0.0/satellite-hunter-windows-x64.zip)

<img src="assets/readme/hero-en.svg" width="100%" alt="Satellite Hunter ground station simulator. An example ISS pass over Beijing on 1 November 2026 peaks at 49.6° elevation.">

# What can you capture in 8 minutes and 22 seconds?

That’s roughly how long the International Space Station (ISS) stays above the Beijing station’s elevation limit in the forecast for 1 November 2026. In **Satellite Hunter**, you can put a station in your own city, predict the next pass and see how much data you can collect before the signal fades. The game simulates reception, so you can play without a radio.

## Your first pass

1. **Pick a site.** Open a save, choose **Place station** in Orbit Explorer and click the globe. Keep the default minimum elevation of 5°. Your first station is free and comes with a whip antenna and a starter receiver.
2. **Find the ISS.** Search for `25544` in **Space Stations** and select **ISS (ZARYA)**. The details panel shows pass times, durations and peak elevations for the next 48 hours at your site.
3. **Schedule a pass.** Choose **Create capture task** to book the next available pass. In **Mission Control**, click **Start**. Fast-forward while you wait, then switch back to 1× or 10× just before the pass.
4. **Follow the signal.** As the ISS crosses your elevation limit at acquisition of signal (AOS), watch the signal-to-noise ratio, Doppler shift and data counter. Check your results after loss of signal (LOS).

Try a different antenna or a pass with a higher peak elevation. How much did the data total change? [Gameplay and automatic scheduling](docs/gameplay.md)

<details>
<summary>See the Windows tutorial and browser screenshots</summary>

<img src="assets/readme/windows-desktop.webp" width="100%" alt="Windows tutorial over the Orbit Explorer globe, satellite catalog and time controls">

<img src="assets/readme/current-desktop.png" width="100%" alt="Desktop browser showing the main menu, ground station photos and saved games">

<img src="assets/readme/current-mobile.png" width="390" alt="Narrow browser layout on a phone-sized screen">

</details>

## Run from source

You’ll need Python 3.11+ available as `python`, Node.js 20+ and a WebGL browser. The first launch downloads dependencies. From the repository root, run the script for your platform.

- On Windows, run `scripts\dev.bat` or double-click the file.
- On Git Bash, Linux or macOS, run `bash scripts/dev.sh`.

Open the [local game](http://localhost:5273). The script also starts the [local API](http://localhost:8000/docs). Saves, cached orbital data and recordings default to `backend/data/`.

**Portable Windows build.** [Download the v1.0.0 ZIP](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.0.0/satellite-hunter-windows-x64.zip), extract the entire archive and open `Satellite Hunter.exe`. This is an older release. Run the current source for the bundled offline catalogs, updated satellite picking and orbit display, and search shortcuts. Enter searches immediately and Esc clears the field.

## Where the orbit and signal come from

**Pass forecasts** use public orbital elements and run locally with SGP4. The curve above comes from the [bundled ISS elements](backend/app/data/orbit_seed/stations.json) and the [pass predictor](backend/app/services/orbit/passes.py). The example station sits at 39.9042° N, 116.4074° E and 43.5 m altitude, with a 5° elevation limit. Your forecast depends on the site, date and elements.

- **Offline tracking.** The source includes 52 weather, 154 amateur radio and 20 space station group records. Set `SH_ORBIT_OFFLINE=true` before launch to use only local satellite elements. Forecast accuracy generally declines farther from the element epoch. [Catalog sources, updates and Solar System models](docs/public-orbital-catalogs.md)
- **Simulated reception.** A simplified link budget estimates signal quality and data yield under the label `SIMULATED_RF`. Live SDR reception is unavailable.
- **Real recordings.** Import your own IQ file into **Signal Lab** to inspect waveforms, spectra and waterfalls. Decoding requires a separate [SatDump installation](docs/satdump.md). Adapter tests use a mock executable. Real decoding remains unverified.

<details>
<summary>Development · Tests, pass prediction benchmark and Windows builds</summary>

Start each command block at the repository root. For the backend, activate the environment created by the launch script with `.\backend\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source backend/.venv/bin/activate` on Linux or macOS.

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m pytest -q
python tests/benchmark_passes.py 7b3b134
```

The [offline benchmark](backend/tests/benchmark_passes.py) needs commit `7b3b134` in your local Git history. It compares three forecast scenarios across 20 bundled space station records, checks pass boundaries and peaks, then reports median times over five runs.

```sh
cd frontend
npm ci
npm run test
npm run build
```

To package the Windows x64 app, install Node.js 24 and `uv`. Run [`node desktop/build.cjs`](desktop/build.cjs) from the repository root. Output goes to `desktop/dist/`. [CI](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/ci.yml) · [Desktop CI](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/windows-desktop.yml)

</details>

[Architecture](docs/architecture.md) · [API](docs/api.md) · [Orbit data](docs/orbit-data.md) · [Known limits](docs/known-issues.md) · [Author LINYEANSHU](https://github.com/LINYEANSHU)

The code uses the [MIT license](LICENSE). [SatNOGS snapshots](backend/app/data/orbit_seed/SATNOGS-DATA.md) use CC BY-SA 4.0. SatDump runs separately under GPL-3.0. See [third-party credits](docs/licenses.md) and in-game image credits for other sources.
