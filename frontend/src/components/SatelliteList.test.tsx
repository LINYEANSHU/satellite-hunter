import { act, fireEvent, render } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { LanguageProvider } from '../i18n'
import { useCatalogStore } from '../stores/catalogStore'
import SatelliteList from './SatelliteList'

afterEach(() => {
  useCatalogStore.setState(useCatalogStore.getInitialState(), true)
  vi.useRealTimers()
  localStorage.clear()
})

it('Enter 即时搜索，Esc 和清除按钮取消待执行的搜索并保持输入焦点', () => {
  vi.useFakeTimers()
  localStorage.setItem('sh-lang', 'zh')
  const loadSatellites = vi.fn(async () => {})
  useCatalogStore.setState({ loadGroups: vi.fn(), startPolling: vi.fn(), loadSatellites })
  const view = render(<LanguageProvider><SatelliteList /></LanguageProvider>)
  const input = view.getByTestId('sat-search')
  fireEvent.change(input, { target: { value: '25544' } })
  fireEvent.keyDown(input, { key: 'Enter' })
  expect(useCatalogStore.getState().search).toBe('25544')
  fireEvent.change(input, { target: { value: 'ISS' } })
  fireEvent.keyDown(input, { key: 'Escape' })
  act(() => vi.advanceTimersByTime(500))
  expect(useCatalogStore.getState().search).toBe('')
  fireEvent.change(input, { target: { value: '42' } })
  fireEvent.click(view.getByRole('button', { name: '清空搜索（Esc）' }))
  expect(document.activeElement).toBe(input)
  act(() => vi.advanceTimersByTime(500))
  expect(loadSatellites).toHaveBeenCalledTimes(3)
  view.unmount()
})
