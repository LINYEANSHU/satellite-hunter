**简体中文** · [English](README.en.md)　|　[运行当前源码](#从源码运行) · [Windows x64 旧版下载](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.0.0/satellite-hunter-windows-x64.zip)

<img src="assets/readme/hero.svg" width="100%" alt="Satellite Hunter 地面站模拟。2026 年 11 月 1 日北京站的 ISS 过境示例，最高仰角 49.6°">

# 8 分 22 秒，能收到多少数据？

按封面这次预报，2026 年 11 月 1 日，国际空间站（ISS）在北京站的接收窗口约有 8 分 22 秒。在 **Satellite Hunter** 里，你可以把地面站建在自己的城市，算出下一次过境，看看从信号出现到消失能收下多少数据。接收过程由游戏模拟，无需无线电设备。

## 第一趟过境

1. **选址。** 进入存档，在「轨道探索」点「选址建站」，再点地球上的目标位置。保留默认的 5° 最小仰角。首站免费，自带鞭状天线和入门接收机。
2. **找 ISS。** 在「空间站」分组搜索 `25544`，选中 **ISS (ZARYA)**。详情会列出本站未来 48 小时的过境时间、时长和最高仰角。
3. **安排接收。** 点「建立接收任务」预约下一次可用过境，再到「任务控制」点「启动」。窗口开始前可以快进，临近时调回 1× 或 10×。
4. **读懂信号。** 升到仰角门限时（AOS），留意信噪比、多普勒频移和数据量。降回门限后（LOS），查看任务结果。

下一趟试试换一副天线，或挑一次最高仰角更大的过境，比较两趟收下的数据量。[更多玩法与自动调度](docs/gameplay.md)

<details>
<summary>查看游戏截图 · Windows 新手引导与浏览器界面</summary>

<img src="assets/readme/windows-desktop.webp" width="100%" alt="Windows 版轨道探索界面的新手引导，背景为卫星目录、地球和时间控制栏">

<img src="assets/readme/current-desktop.png" width="100%" alt="桌面浏览器中的主菜单、地面站照片和存档列表">

<img src="assets/readme/current-mobile.png" width="390" alt="手机宽度下的浏览器界面">

</details>

## 从源码运行

准备 Python 3.11+（命令为 `python`）、Node.js 20+ 和支持 WebGL 的浏览器。首次安装依赖需要联网。在仓库根目录运行对应脚本。

- Windows 使用 `scripts\dev.bat`，也可以直接双击该文件。
- Git Bash、Linux 或 macOS 使用 `bash scripts/dev.sh`。

打开 [本地游戏](http://localhost:5273)。脚本也会启动 [本地 API](http://localhost:8000/docs)。存档、轨道缓存和录波默认保存在 `backend/data/`。

**Windows 免安装版**也可直接[下载 v1.0.0 ZIP](https://github.com/LINYEANSHU/satellite-hunter/releases/download/windows-v1.0.0/satellite-hunter-windows-x64.zip)，完整解压后双击 `Satellite Hunter.exe`。这是较早的版本。当前源码提供离线目录，改进了卫星选取和轨道显示。搜索时按 Enter 立即查找，按 Esc 清空。

## 轨道怎么算，信号从哪来

**过境预报**使用公开轨道根数，在本机通过 SGP4 计算。封面曲线取自[随附的 ISS 根数](backend/app/data/orbit_seed/stations.json)，由[过境算法](backend/app/services/orbit/passes.py)计算。示例站点位于北纬 39.9042°、东经 116.4074°，海拔 43.5 米，仰角门限 5°。实际窗口随站址、日期和根数变化。

- **离线观测。** 源码附带 52 条气象、154 条业余无线电和 20 条空间站组记录。启动前设置 `SH_ORBIT_OFFLINE=true` 可只用本地卫星根数。预测时刻离根数历元越远，误差通常越大。[目录来源、更新与太阳系模型](docs/public-orbital-catalogs.md)
- **模拟接收。** 游戏用简化链路预算估算信噪比和数据量，标为 `SIMULATED_RF`。目前不支持实时 SDR 收信。
- **真实录波。** 在「信号实验室」导入自己的 IQ 文件，检查波形、频谱和瀑布图。解码需另装 [SatDump](docs/satdump.md)。适配测试使用模拟程序，尚未验证真实解码。

<details>
<summary>开发与验证 · 测试、过境性能基准、Windows 打包</summary>

以下命令分别从仓库根目录开始。后端使用启动脚本创建的虚拟环境，先在 Windows PowerShell 运行 `.\backend\.venv\Scripts\Activate.ps1`，或在 Linux / macOS 运行 `source backend/.venv/bin/activate`。

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m pytest -q
python tests/benchmark_passes.py 7b3b134
```

[离线基准](backend/tests/benchmark_passes.py)需要本地 Git 历史包含 `7b3b134`。它用空间站组的 20 条记录对比三个预测场景，先核对过境起止时刻与峰值，再报告五轮计时的中位数。

```sh
cd frontend
npm ci
npm run test
npm run build
```

Windows x64 打包需要 Node.js 24 和 `uv`。在仓库根目录运行 [`node desktop/build.cjs`](desktop/build.cjs)，产物位于 `desktop/dist/`。[常规 CI](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/ci.yml) · [桌面版 CI](https://github.com/LINYEANSHU/satellite-hunter/actions/workflows/windows-desktop.yml)

</details>

[架构](docs/architecture.md) · [API](docs/api.md) · [轨道数据](docs/orbit-data.md) · [已知限制](docs/known-issues.md) · [作者 LINYEANSHU](https://github.com/LINYEANSHU)

代码采用 [MIT](LICENSE)。[SatNOGS 数据快照](backend/app/data/orbit_seed/SATNOGS-DATA.md)采用 CC BY-SA 4.0，独立运行的 SatDump 采用 GPL-3.0。其他来源见[许可与素材说明](docs/licenses.md)和游戏内图片署名。
