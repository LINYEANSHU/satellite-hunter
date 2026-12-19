import { useEffect } from 'react'
import { useThree } from '@react-three/fiber'

/**
 * 混合帧驱动：替代 R3F 内置 rAF 循环（frameloop="never"）。
 *
 * 相机和动态层变化时立即渲染，静止时每 500ms 兜底刷新异步纹理等变化。
 * rAF 被节流时由定时器接管，隐藏页面不绘制。动态层在需要重绘时返回 true。
 */
type FrameCallback = () => boolean | void
const callbacks = new Set<FrameCallback>()
// React 提交可移除轨迹和选中标记，即使剩下的图层都没有动画也需要重画一次。
let layerRevision = 0

export function useFrameCallback(cb: FrameCallback) {
  useEffect(() => {
    callbacks.add(cb)
    layerRevision++
    return () => {
      callbacks.delete(cb)
      layerRevision++
    }
  })
}

export default function FrameDriver({ hz = 20 }: { hz?: number }) {
  const gl = useThree((s) => s.gl)
  const scene = useThree((s) => s.scene)
  const camera = useThree((s) => s.camera)

  useEffect(() => {
    let raf = 0
    let rafFired = false
    let unmounted = false
    const lastCamera = camera.matrixWorld.clone()
    const lastProjection = camera.projectionMatrix.clone()
    let idleDeadline = 0
    let drawnRevision = -1
    let width = 0
    let height = 0

    const tick = () => {
      if (document.hidden) return
      let changed = drawnRevision !== layerRevision
      if (unmounted) return
      callbacks.forEach((fn) => {
        try {
          if (fn()) changed = true
        } catch (e) {
          // 单个回调失败不阻塞渲染
        }
      })
      camera.updateMatrixWorld()
      const canvas = gl.domElement
      const time = performance.now()
      if (!changed && time < idleDeadline && width === canvas.width && height === canvas.height
        && lastCamera.equals(camera.matrixWorld) && lastProjection.equals(camera.projectionMatrix)) return
      lastCamera.copy(camera.matrixWorld)
      lastProjection.copy(camera.projectionMatrix)
      drawnRevision = layerRevision
      width = canvas.width
      height = canvas.height
      idleDeadline = time + 500
      gl.render(scene, camera)
    }

    const loop = () => {
      if (unmounted) return
      rafFired = true
      tick()
      raf = requestAnimationFrame(loop)
    }
    raf = requestAnimationFrame(loop)

    // rAF 节流检测：一个间隔内 rAF 没触发 → 手动 tick
    const iv = window.setInterval(() => {
      if (!rafFired) tick()
      rafFired = false
    }, 1000 / hz)

    return () => {
      unmounted = true
      cancelAnimationFrame(raf)
      window.clearInterval(iv)
    }
  }, [gl, scene, camera, hz])

  return null
}
