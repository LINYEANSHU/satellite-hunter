import { useMemo } from 'react'
import type { ThreeEvent } from '@react-three/fiber'
import { useFrameCallback } from './FrameDriver'
import { BufferAttribute, BufferGeometry, DynamicDrawUsage, Sphere, Vector3 } from 'three'
import { useCatalogStore, type PositionSample } from '../stores/catalogStore'
import { useTimeStore } from '../stores/gameStore'
import { useStationStore } from '../stores/stationStore'
import { KM_TO_UNIT } from './coords'

/** 按类别的卫星点颜色 */
const GROUP_COLORS: Record<string, string> = {
  stations: '#fbbf24',
  weather: '#38bdf8',
  amateur: '#34d399',
  science: '#fbbf24',
  visual: '#e2e8f0',
  geo: '#f472b6',
  active: '#38bdf8',
  user_imported: '#fbbf24',
}

/** 仅在采样或插值系数改变时更新，拾取始终使用当前显示的点序。 */
export function createSatelliteBuffer(capacity = 2500) {
  const geometry = new BufferGeometry()
  const positions = new BufferAttribute(new Float32Array(capacity * 3), 3)
  positions.setUsage(DynamicDrawUsage)
  geometry.setAttribute('position', positions)
  geometry.setDrawRange(0, 0)
  geometry.boundingSphere = new Sphere(new Vector3(), 100)
  const ids: number[] = []
  let lastSamples: PositionSample[] | undefined
  let lastAlpha = -1

  function update(samples: PositionSample[], simT: number) {
    const latest = samples[samples.length - 1]
    const prev = samples.length > 1 ? samples[0] : null
    const span = prev ? latest.t - prev.t : 0
    const a = prev && span > 0 ? Math.min(1, Math.max(0, (simT - prev.t) / span)) : 1
    if (lastSamples === samples && a === lastAlpha) return false
    lastSamples = samples
    lastAlpha = a
    if (!latest) {
      ids.length = 0
      geometry.setDrawRange(0, 0)
      return true
    }

    let i = 0
    for (const [id, p1] of latest.byId) {
      if (i >= capacity) break
      ids[i] = id
      let x = p1[0]
      let y = p1[1]
      let z = p1[2]
      if (prev && a < 1) {
        const p0 = prev.byId.get(id)
        if (p0) {
          x = p0[0] + (p1[0] - p0[0]) * a
          y = p0[1] + (p1[1] - p0[1]) * a
          z = p0[2] + (p1[2] - p0[2]) * a
        }
      }
      // ECEF(km) → 场景：缩放 + 轴映射 (x, y, z)_ecef → (x, z, -y)
      positions.setXYZ(i, x * KM_TO_UNIT, z * KM_TO_UNIT, -y * KM_TO_UNIT)
      i++
    }
    ids.length = i
    geometry.setDrawRange(0, i)
    if (i) {
      positions.clearUpdateRanges()
      positions.addUpdateRange(0, i * 3)
      positions.needsUpdate = true
    }
    return true
  }

  return { geometry, update, ids }
}

/** 卫星点层仅对显示做插值，真实位置由后端 SGP4 计算。 */
export default function SatelliteLayer({ onPick }: { onPick?: (noradId: number | null) => void }) {
  const currentGroup = useCatalogStore((s) => s.currentGroup)
  const baseColor = GROUP_COLORS[currentGroup] ?? '#38bdf8'
  const { geometry, update, ids } = useMemo(() => createSatelliteBuffer(), [])
  useFrameCallback(() => update(useCatalogStore.getState().samples, useTimeStore.getState().now()))

  const handlePointerDown = (e: ThreeEvent<PointerEvent>) => {
    if (!onPick || useStationStore.getState().placementMode) return
    const id = ids[e.index ?? -1]
    if (id === undefined) return
    e.stopPropagation()
    onPick(id)
  }

  return (
    <points
      geometry={geometry}
      onPointerDown={handlePointerDown}
      frustumCulled={false}
    >
      <pointsMaterial
        size={0.022}
        sizeAttenuation
        vertexColors={false}
        color={baseColor}
        transparent
        opacity={0.9}
        depthWrite={false}
      />
    </points>
  )
}
