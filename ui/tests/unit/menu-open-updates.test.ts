/** @vitest-environment jsdom */

import { readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, render, renderHook, screen } from '@testing-library/react'
import { createElement } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import * as ipc from '../../src/main/ipc'
import { getPreloadApiKeys } from '../../src/main/preload'
import { SettingsPage } from '../../src/renderer/src/features/settings/SettingsPage'
import { currentRoute, navigateShell } from '../../src/renderer/src/lib/shell-nav'

/**
 * Session 107 (MEU-179): the menu's Check for updates reaches the renderer as a push
 * (MENU_PUSH_CHANNEL) and opens Settings at the Updates card (OPEN_UPDATES). `updates-open.ts` is
 * found through `import.meta.glob` and its exports are asserted first, so while it is missing each
 * test fails by assertion and not by an import error.
 */

const UPDATES_SECTION = 'updates-settings'
const OPEN_UPDATES_EVENT = 'av-kit:settings:open-updates'
const JSON_HEADERS = { 'Content-Type': 'application/json' }
const OPEN_PATH = '../../src/renderer/src/features/settings/updates-open.ts'

type OpenModule = {
  requestOpenUpdates?: () => void
  useMenuOpenUpdates?: () => void
  takeHeldOpenUpdates?: () => boolean
}
type OpenApi = Required<OpenModule>

const openLoaders = import.meta.glob<OpenModule>('../../src/renderer/src/features/settings/updates-open.ts')

async function loadOpen(): Promise<OpenApi> {
  const load = openLoaders[OPEN_PATH]
  expect(load, 'updates-open.ts exists').toBeTypeOf('function')
  const mod = load ? await load() : {}
  for (const name of ['requestOpenUpdates', 'useMenuOpenUpdates', 'takeHeldOpenUpdates'] as const) {
    expect(typeof mod[name], `updates-open.ts exports ${name}`).toBe('function')
  }
  return mod as OpenApi
}

const here = dirname(fileURLToPath(import.meta.url))
const uiRoot = resolve(here, '../..')

let pushes: Array<() => void>
let client: QueryClient
// Setup repair (D-1629): RTL's cleanup() unmounts every root, the renderHook one too, so the
// test's own teardown unmounts only the Settings render.
let settingsView: { unmount: () => void } | undefined

function mockApi(): void {
  pushes = []
  window.api = {
    getBackendUrl: async () => 'http://127.0.0.1:51234/api/v1',
    getToken: async () => 'gui-nonce',
    logStartupMetric: () => undefined,
    showDirectoryDialog: async () => undefined,
    showFileDialog: async () => undefined,
    showFilesDialog: async () => [],
    getPathForFile: () => 'C:/e2e/sample.mp4',
    openPath: async () => undefined,
    showItemInFolder: async () => undefined,
    readClipboardText: async () => '',
    writeClipboardText: async () => undefined,
    readTextFile: async () => ({ text: '', basename: 'x.txt' }),
    copyMcpConfig: async () => ({ ok: true as const }),
    subscribeLogs: () => () => undefined,
    getLogSnapshot: async () => [],
    getSetupReadiness: async () => ({ descriptorPresent: true, portOk: true, modelsDirWritable: true }),
    getMcpAccessStatus: async () => ({ tokenPresent: true }),
    captureRegion: async () => undefined,
    getHotkeyStatus: async () => ({ accelerator: 'F2', registered: true, inUse: false }),
    loginItemGet: async () => ({ supported: false, reason: 'not-packaged', enabled: false, minimized: false }),
    loginItemSet: async () => ({ supported: false, reason: 'not-packaged', enabled: false, minimized: false }),
    onInboxChanged: () => () => undefined,
  } as Window['api']
  ;(window.api as unknown as Record<string, unknown>).onMenuOpenUpdates = (cb: () => void) => {
    pushes.push(cb)
    return () => {
      pushes = pushes.filter((entry) => entry !== cb)
    }
  }
}

function installFetch(): void {
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    const json = (payload: unknown) => new Response(JSON.stringify(payload), { status: 200, headers: JSON_HEADERS })
    if (init?.method === 'PUT') return json({})
    if (url.includes('/settings/downloader')) {
      return json({ path: 'C:/dl', ffmpeg_path: '', cookie_mode: 'none', deno_path: '' })
    }
    if (url.includes('/settings/app')) return json({ log_level: 'INFO', log_to_file: false, console_visible: true })
    if (url.includes('/settings/ui')) return json({ theme: 'dark' })
    if (url.includes('/health/dependencies')) {
      return json({
        yt_dlp: { available: true, version: '2026.10.26' },
        ffmpeg: { available: true, version: '7.1', path: 'C:/ffmpeg.exe' },
      })
    }
    if (url.includes('/settings/')) return json({})
    return new Response(JSON.stringify({ error: { message: 'unexpected' } }), { status: 422 })
  })
  vi.stubGlobal('fetch', fetchMock)
  window.fetch = fetchMock as typeof window.fetch
}

async function renderSettings(): Promise<HTMLElement> {
  installFetch()
  settingsView = render(createElement(QueryClientProvider, { client }, createElement(SettingsPage)))
  await vi.waitFor(() => {
    expect(screen.queryByTestId(UPDATES_SECTION), UPDATES_SECTION).not.toBeNull()
  })
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, 0))
  })
  return screen.getByTestId(UPDATES_SECTION)
}

function activeTestId(): string | null {
  return document.activeElement instanceof HTMLElement ? document.activeElement.dataset.testid ?? null : null
}

beforeEach(() => {
  client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } })
  mockApi()
  window.location.hash = ''
})

afterEach(() => {
  cleanup()
  client.clear()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
  window.location.hash = ''
})

describe('MEU-179 OPEN_UPDATES', () => {
  it('AC-179.5 a push reveals Updates on Settings, and is held until Settings mounts elsewhere', async () => {
    const open = await loadOpen()

    // The push: the hook listens through window.api.onMenuOpenUpdates and calls requestOpenUpdates.
    const hook = renderHook(() => open.useMenuOpenUpdates())
    expect(pushes, 'the hook subscribes once').toHaveLength(1)

    // Received: Settings is mounted, takes the event and reveals the Updates section.
    navigateShell('/settings')
    const section = await renderSettings()
    expect(activeTestId(), 'nothing revealed before the push').not.toBe(UPDATES_SECTION)
    const seen: boolean[] = []
    const onEvent = (event: Event) => {
      seen.push(event.cancelable)
    }
    window.addEventListener(OPEN_UPDATES_EVENT, onEvent)
    await act(async () => {
      pushes[0]?.()
    })
    window.removeEventListener(OPEN_UPDATES_EVENT, onEvent)
    expect(seen, 'one cancelable event').toEqual([true])
    await vi.waitFor(() => {
      expect(document.activeElement, 'Updates revealed').toBe(section)
    })
    expect(open.takeHeldOpenUpdates(), 'a received request is not held').toBe(false)
    settingsView?.unmount()

    // Held: a push on the Download page navigates to Settings; Settings takes it once on mount.
    navigateShell('/')
    await act(async () => {
      pushes[0]?.()
    })
    expect(currentRoute(), 'the push navigates to Settings').toBe('/settings')
    const heldSection = await renderSettings()
    await vi.waitFor(() => {
      expect(document.activeElement, 'the held request revealed Updates').toBe(heldSection)
    })
    expect(open.takeHeldOpenUpdates(), 'the held request is taken once').toBe(false)
    settingsView?.unmount()
    hook.unmount()
    expect(pushes, 'the hook unsubscribes').toHaveLength(0)

    // Dropped: a route change away from Settings before mount drops the held request.
    navigateShell('/')
    await act(async () => {
      open.requestOpenUpdates()
    })
    expect(currentRoute()).toBe('/settings')
    navigateShell('/transcript')
    navigateShell('/settings')
    await renderSettings()
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0))
    })
    expect(activeTestId(), 'a dropped request reveals nothing').not.toBe(UPDATES_SECTION)
    expect(open.takeHeldOpenUpdates(), 'nothing is held after a drop').toBe(false)
  })
})

describe('MEU-179 MENU_PUSH_CHANNEL', () => {
  it('AC-179.6 the push channel is not a renderer channel and its preload key comes before pasteCaptureImage', async () => {
    const channel = (ipc as Record<string, unknown>).MENU_OPEN_UPDATES_CHANNEL
    expect(channel, 'MENU_OPEN_UPDATES_CHANNEL').toBe('menu-open-updates')
    expect(ipc.RENDERER_TO_MAIN_CHANNELS).toHaveLength(25)
    expect(ipc.RENDERER_TO_MAIN_CHANNELS as readonly string[]).not.toContain('menu-open-updates')
    await expect(ipc.handleIpc('menu-open-updates', undefined, {})).resolves.toMatchObject({ ok: false })

    const keys = getPreloadApiKeys()
    expect(keys[keys.length - 1]).toBe('pasteCaptureImage')
    expect(keys[keys.length - 2], 'onMenuOpenUpdates just before pasteCaptureImage').toBe('onMenuOpenUpdates')
    const preload = readFileSync(join(uiRoot, 'src/main/preload.ts'), 'utf8')
    expect(preload).toContain("ipcRenderer.on('menu-open-updates', listener)")
    expect(preload).toContain("ipcRenderer.removeListener('menu-open-updates', listener)")
    const envTypes = readFileSync(join(uiRoot, 'src/renderer/src/env.d.ts'), 'utf8')
    expect(envTypes).toContain('onMenuOpenUpdates?: (cb: () => void) => () => void')
  })
})
