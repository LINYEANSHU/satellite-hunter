"""过境预测：粗扫描 + 二分细化，输出 AOS/LOS/TCA/最大仰角/方位角。

算法：以 coarse_step（默认 30s）扫描仰角曲线，检测仰角越过 min_el 的
区间边界，再用二分法将边界细化到 1 秒内。按可见区间内的谷底分段，
用黄金分割搜索逐峰细化，并与预测窗口端点比较。
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import lru_cache

import numpy as np
from sgp4.api import Satrec

from app.services.orbit import transforms as tf


@dataclass
class Pass:
    satellite_id: int
    aos: datetime
    los: datetime
    tca: datetime
    max_elevation_deg: float
    aos_azimuth_deg: float
    los_azimuth_deg: float
    tca_azimuth_deg: float
    duration_s: float
    min_elevation_deg: float

    def as_dict(self) -> dict:
        return {
            "satellite_id": self.satellite_id,
            "aos": self.aos.isoformat() + "Z",
            "los": self.los.isoformat() + "Z",
            "tca": self.tca.isoformat() + "Z",
            "max_elevation_deg": round(self.max_elevation_deg, 2),
            "aos_azimuth_deg": round(self.aos_azimuth_deg, 1),
            "los_azimuth_deg": round(self.los_azimuth_deg, 1),
            "tca_azimuth_deg": round(self.tca_azimuth_deg, 1),
            "duration_s": round(self.duration_s, 1),
            "min_elevation_deg": self.min_elevation_deg,
        }


def _time_grid(times_s: np.ndarray, jd0: float, fr0: float):
    """同一窗口的卫星共用儒略日与地球自转角。"""
    days = times_s / 86400.0
    whole = np.floor(days)
    jd = jd0 + whole
    fr = fr0 + (days - whole)
    # 修进位
    over = fr >= 1.0
    jd[over] += 1.0
    fr[over] -= 1.0

    theta = tf.gmst_deg_array(jd, fr) * math.pi / 180.0
    return jd, fr, np.cos(theta), np.sin(theta)


@lru_cache(maxsize=8)
def _scan_grid(jd0: float, fr0: float, step: float, start: int, stop: int, total_s: float):
    # 仅缓存与卫星、测站无关的只读时间网格，8 × 8193 × 5 个 float64 约 2.5 MiB。
    times = np.arange(start, stop + 1, dtype=float) * step
    times[-1] = min(times[-1], total_s)
    return times, _time_grid(times, jd0, fr0)


def _topocentric_series(sat: Satrec, station_ecef: np.ndarray, grid) -> tuple[np.ndarray, np.ndarray]:
    """批量计算从测站指向卫星的 ECEF 向量和 SGP4 错误码。"""
    jd, fr, c, s = grid
    err, r_teme, _ = sat.sgp4_array(jd, fr)
    x, y, z = r_teme[:, 0], r_teme[:, 1], r_teme[:, 2]
    topoc = np.stack([c * x + s * y, -s * x + c * y, z]) - station_ecef[:, None]
    return topoc, err


def _elevation_series(
    sat: Satrec,
    station_ecef: np.ndarray,
    times_s: np.ndarray,
    jd0: float,
    fr0: float,
    enu: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """批量计算相对时间(秒)数组对应的仰角与方位角。"""
    topoc, err = _topocentric_series(sat, station_ecef, _time_grid(times_s, jd0, fr0))
    if enu is None:
        enu = tf.station_enu_matrix(station_ecef)
    east, north, up = enu @ topoc
    el = np.degrees(np.arctan2(up, np.sqrt(east * east + north * north)))
    az = np.degrees(np.arctan2(east, north)) % 360.0
    el[err != 0] = -90.0  # 传播失败的点视为不可见
    return el, az


def _observer(sat: Satrec, station_ecef: np.ndarray, enu: np.ndarray, jd0: float, fr0: float):
    """细化只探测单点，保留与批量扫描相同的时间拆分和站心坐标系。"""
    sx, sy, sz = station_ecef.tolist()
    (ex, ey, _), (nx, ny, nz), (ux, uy, uz) = enu.tolist()

    def observe(t: float) -> tuple[float, float]:
        days = t / 86400.0
        whole = math.floor(days)
        jd, fr = jd0 + whole, fr0 + (days - whole)
        if fr >= 1.0:
            jd, fr = jd + 1.0, fr - 1.0
        err, (x, y, z), _ = sat.sgp4(jd, fr)
        if err:
            return -90.0, math.nan
        theta = tf.gmst_deg(jd + fr) * math.pi / 180.0
        c, s = math.cos(theta), math.sin(theta)
        dx, dy, dz = c * x + s * y - sx, -s * x + c * y - sy, z - sz
        east = ex * dx + ey * dy
        north = nx * dx + ny * dy + nz * dz
        up = ux * dx + uy * dy + uz * dz
        return math.degrees(math.atan2(up, math.hypot(east, north))), math.degrees(math.atan2(east, north)) % 360.0

    return observe


def _bisect_cross(observe, t_lo_s: float, t_hi_s: float, min_el: float, rising: bool) -> float:
    """在 [t_lo, t_hi] 内二分仰角=min_el 的交点。rising=True 表示升起(AOS)，False 表示落下(LOS)。"""
    for _ in range(20):
        mid = 0.5 * (t_lo_s + t_hi_s)
        if t_hi_s - t_lo_s < 1.0:
            return mid
        above = observe(mid)[0] >= min_el
        if (rising and above) or (not rising and not above):
            t_hi_s = mid
        else:
            t_lo_s = mid
    return 0.5 * (t_lo_s + t_hi_s)


def _max_elevation(observe, t_aos_s: float, t_los_s: float) -> tuple[float, float, float]:
    """单峰区间内最大仰角与对应时刻。返回 (t, max_el, az)。

    黄金分割搜索每轮复用一个探测值。30 轮将 ≤20min 的搜索区间收窄至 1ms 以内。
    """
    lo, hi = t_aos_s, t_los_s
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    m1, m2 = hi - ratio * (hi - lo), lo + ratio * (hi - lo)
    el1, el2 = observe(m1)[0], observe(m2)[0]
    for _ in range(30):
        if el1 < el2:
            lo, m1, el1 = m1, m2, el2
            m2 = lo + ratio * (hi - lo)
            el2 = observe(m2)[0]
        else:
            hi, m2, el2 = m2, m1, el1
            m1 = hi - ratio * (hi - lo)
            el1 = observe(m1)[0]
    t = 0.5 * (lo + hi)
    el, az = observe(t)
    return t, el, az


def predict_passes(
    sat: Satrec,
    satellite_id: int,
    station_lat: float,
    station_lon: float,
    station_alt_km: float,
    start: datetime,
    end: datetime,
    min_elevation_deg: float = 5.0,
    coarse_step_s: float = 30.0,
    max_passes: int = 50,
    *,
    peak_elevation_range: tuple[float, float] | None = None,
) -> list[Pass]:
    """预测 [start, end] 内的可见过境。按峰值筛选时只考虑完整过境。"""
    if end <= start or max_passes <= 0:
        return []
    if coarse_step_s <= 0:
        raise ValueError("coarse_step_s 必须为正")
    station_ecef = tf.geodetic_to_ecef(station_lat, station_lon, station_alt_km)
    enu = tf.station_enu_matrix(station_ecef)  # 全程复用，避免每个采样点重复推导
    jd0, fr0 = tf.jday_utc(start)
    total_s = (end - start).total_seconds()

    observe = _observer(sat, station_ecef, enu, jd0, fr0)
    min_sin = math.sin(math.radians(min_elevation_deg))
    steps = math.ceil(total_s / coarse_step_s)
    passes: list[Pass] = []
    seg_start = None
    valleys: list[float] = []
    previous_sin = -math.inf
    # 任务规划只需下一次匹配过境。分段传播，保留相邻段的公共端点和未结束的过境。
    batch = 256 if max_passes == 1 else 8192
    for offset in range(0, steps, batch):
        chunk, grid = _scan_grid(jd0, fr0, coarse_step_s, offset, min(offset + batch, steps), total_s)
        # 仰角在 [-90°, 90°]，正弦单调。比较天顶方向投影即可，不必逐点算方位角。
        topoc, err = _topocentric_series(sat, station_ecef, grid)
        up = np.einsum("i,ij->j", enu[2], topoc)
        ranges = np.sqrt(np.einsum("ij,ij->j", topoc, topoc))
        sin_el = up / ranges
        visible = (err == 0) & (sin_el >= min_sin)
        if offset == 0 and visible[0] and peak_elevation_range is None:
            seg_start = 0.0
        # 高轨卫星可能连续可见数日。把谷底与升落边界按时间顺序一起处理，
        # 只在谷底切分极值搜索区间，不把一次过境拆成多个任务。
        events = visible[:-1] != visible[1:]
        events[1:] |= (
            visible[:-2] & visible[1:-1] & visible[2:]
            & (sin_el[:-2] > sin_el[1:-1]) & (sin_el[1:-1] <= sin_el[2:])
        )
        # 公共端点的左邻点来自上一批，右邻点来自本批。
        if visible[0] and visible[1] and previous_sin > sin_el[0] <= sin_el[1]:
            events[0] = True
        previous_sin = float(sin_el[-2]) if visible[-2] else -math.inf
        for k in np.flatnonzero(events):
            if visible[k] and visible[k + 1]:
                if seg_start is not None:
                    valleys.append(float(chunk[k]))
                continue
            rising = bool(visible[k + 1])
            if not rising and seg_start is None:
                continue
            edge = _bisect_cross(observe, float(chunk[k]), float(chunk[k + 1]), min_elevation_deg, rising)
            if rising:
                seg_start = edge
            else:
                _emit(passes, observe, satellite_id, start, seg_start, edge, min_elevation_deg,
                      valleys, peak_elevation_range)
                seg_start = None
                valleys.clear()
                if len(passes) >= max_passes:
                    return passes
    if seg_start is not None and peak_elevation_range is None:
        _emit(passes, observe, satellite_id, start, seg_start, total_s, min_elevation_deg, valleys)

    return passes


def _emit(
    passes, observe, satellite_id, start_dt, t_aos_s, t_los_s, min_el, valleys: list[float],
    peak_elevation_range: tuple[float, float] | None = None,
):
    if t_los_s - t_aos_s < 10.0:  # 过短（低于 10 秒）不作为有效过境
        return
    # 窗口可能从下降段开始，或在上升段结束；此时最高点可以恰好是端点。
    aos_el, aos_az = observe(t_aos_s)
    los_el, los_az = observe(t_los_s)
    t_tca_s, max_el, az_tca = t_aos_s, aos_el, aos_az
    lo = t_aos_s
    for hi in (*valleys, t_los_s):
        t, el, az = _max_elevation(observe, lo, hi)
        if el > max_el:
            t_tca_s, max_el, az_tca = t, el, az
        lo = hi
    if los_el > max_el:
        t_tca_s, max_el, az_tca = t_los_s, los_el, los_az
    if peak_elevation_range is not None and not peak_elevation_range[0] <= max_el <= peak_elevation_range[1]:
        return

    passes.append(
        Pass(
            satellite_id=satellite_id,
            aos=start_dt + timedelta(seconds=t_aos_s),
            los=start_dt + timedelta(seconds=t_los_s),
            tca=start_dt + timedelta(seconds=t_tca_s),
            max_elevation_deg=max_el,
            aos_azimuth_deg=aos_az,
            los_azimuth_deg=los_az,
            tca_azimuth_deg=az_tca,
            duration_s=t_los_s - t_aos_s,
            min_elevation_deg=min_el,
        )
    )
