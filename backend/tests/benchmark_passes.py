"""Offline CPU benchmark. From backend run python tests/benchmark_passes.py [HEAD]."""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.services.orbit import passes
from app.services.orbit.omm import satrec_from_omm


def baseline(revision: str) -> ModuleType:
    """Run the trusted local revision of passes.py with identical installed libraries."""
    source = subprocess.check_output(
        ["git", "show", f"{revision}:backend/app/services/orbit/passes.py"], cwd=ROOT
    )
    module = ModuleType("baseline_passes")
    sys.modules[module.__name__] = module
    exec(compile(source, "baseline_passes.py", "exec"), module.__dict__)
    return module


def main() -> None:
    revision = sys.argv[1] if len(sys.argv) > 1 else "7b3b134"
    original = baseline(revision)
    records = json.loads((ROOT / "app/data/orbit_seed/stations.json").read_text(encoding="utf-8"))["records"]
    satellites = [(satrec_from_omm(item), int(item["NORAD_CAT_ID"])) for item in records]
    start = datetime(2026, 11, 1)
    print(f"Baseline {revision}, {len(satellites)} bundled space stations, Beijing, {start.isoformat()} UTC")
    for hours, limit, peak in ((48, 20, None), (72, 1, None), (72, 1, (8, 18))):
        end = start + timedelta(hours=hours)

        def forecast(module):
            return [
                p for sat, nid in satellites
                for p in module.predict_passes(
                    sat, nid, 39.9042, 116.4074, 0.0435, start, end,
                    max_passes=limit, peak_elevation_range=peak,
                )
            ]

        before, after = forecast(original), forecast(passes)
        assert before and len(before) == len(after)
        assert all((a.satellite_id, a.aos, a.los) == (b.satellite_id, b.aos, b.los)
                   for a, b in zip(before, after))
        tca_ms = max(abs((a.tca - b.tca).total_seconds()) for a, b in zip(before, after)) * 1000
        el_deg = max(abs(a.max_elevation_deg - b.max_elevation_deg) for a, b in zip(before, after))
        # Both searches target the same peak. Allow 50 ms, well below the 1 s edge tolerance.
        assert tca_ms < 50 and el_deg < 1e-5
        times = {original: [], passes: []}
        for trial in range(5):
            for module in ((original, passes) if trial % 2 == 0 else (passes, original)):
                t0 = time.perf_counter()
                forecast(module)
                times[module].append((time.perf_counter() - t0) * 1000)
        old, new = (statistics.median(times[m]) for m in (original, passes))
        print(f"{hours}h limit={limit} peak={peak}: {old:.2f} -> {new:.2f} ms ({old / new:.2f}x), "
              f"{len(before)} passes, max TCA delta {tca_ms:.3f} ms, max elevation delta {el_deg:.3g} deg")


if __name__ == "__main__":
    main()
