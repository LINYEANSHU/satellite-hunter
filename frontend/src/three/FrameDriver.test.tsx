import { render } from '@testing-library/react'
import { PerspectiveCamera } from 'three'
import { afterEach, expect, it, vi } from 'vitest'
import FrameDriver, { useFrameCallback } from './FrameDriver'

const state = { gl: { domElement: { width: 640, height: 480 }, render: vi.fn() }, camera: new PerspectiveCamera(), scene: {} }
vi.mock('@react-three/fiber', () => ({
  useThree: (read: (value: typeof state) => unknown) => read(state),
}))

function Selection({ selected }: { selected: boolean }) {
  useFrameCallback(() => selected)
  return null
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

it('静止时取消选中应立即清掉标记，随后恢复按需绘制', () => {
  vi.useFakeTimers()
  let draw = () => {}
  vi.stubGlobal('requestAnimationFrame', (frame: () => void) => { draw = frame; return 1 })
  vi.stubGlobal('cancelAnimationFrame', () => {})
  const scene = (selected: boolean) => <><FrameDriver /><Selection selected={selected} /></>
  const view = render(scene(true))
  try {
    draw()
    expect(state.gl.render).toHaveBeenCalledTimes(1)
    view.rerender(scene(false))
    draw()
    expect(state.gl.render).toHaveBeenCalledTimes(2)
    draw()
    expect(state.gl.render).toHaveBeenCalledTimes(2)
  } finally {
    view.unmount()
  }
})
