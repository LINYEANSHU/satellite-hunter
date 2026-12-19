import { describe, expect, it } from 'vitest'
import type { PositionSample } from '../stores/catalogStore'
import { createSatelliteBuffer } from './SatelliteLayer'

describe('卫星点层', () => {
  it('在两次采样间插值，稳定后不重复上传，空列表不保留可拾取点', () => {
    const layer = createSatelliteBuffer()
    const samples: PositionSample[] = [
      { t: 1000, byId: new Map([[42, [6371, 0, 0]]]) },
      { t: 2000, byId: new Map([[42, [0, 6371, 0]], [17, [0, 0, 6371]]]) },
    ]
    const pos = layer.geometry.getAttribute('position')
    expect(layer.geometry.drawRange.count).toBe(0)
    expect(layer.update(samples, 1500)).toBe(true)
    expect(layer.ids).toEqual([42, 17])
    expect([pos.getX(0), pos.getZ(0), pos.getY(1)]).toEqual([0.5, -0.5, 1])
    expect(layer.update(samples, 2500)).toBe(true)
    expect(layer.update(samples, 3500)).toBe(false)
    expect(layer.update([], 3500)).toBe(true)
    expect(layer.geometry.drawRange.count).toBe(0)
    expect(layer.ids).toEqual([])
  })

  it('索引仅对应已绘制的快照，换组时不沿用旧数据', () => {
    const layer = createSatelliteBuffer(1)
    layer.update([{ t: 1, byId: new Map([[7, [1, 0, 0]], [8, [1, 2, 0]]]) }], 1)
    expect(layer.ids).toEqual([7])
    layer.update([{ t: 1, byId: new Map([[9, [1, 2, 0]]]) }], 1)
    expect(layer.ids).toEqual([9])
    expect(layer.geometry.drawRange.count).toBe(1)
  })
})
