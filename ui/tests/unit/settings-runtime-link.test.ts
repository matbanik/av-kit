/** @vitest-environment jsdom */

import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { createElement, type ComponentType } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { SettingsPage } from '../../src/renderer/src/features/settings/SettingsPage'

/**
 * Session 107: MEU-175's dev sentence in the missing runtime row (DEV_RUNTIME_GUIDANCE, AC-175.5)
 * and MEU-176's Deno link (COPY_LINK_GUIDANCE, DENO_LINK_WHEN_MISSING, AC-176.1 to AC-176.3).
 * `CopyLinkGuidance.tsx` is found through `import.meta.glob` and every lookup is a query, so while
 * the piece is missing each test fails by assertion and not by an import error.
 */

const DENO_URL = 'https://github.com/denoland/deno/releases'
const DEV_SENTENCE = 'In a source checkout, run tools/fetch_deno_windows.ps1.'
const RUNTIME_ROW = 'deps-js-runtime-row'
const RUNTIME_GUIDANCE = 'deps-js-runtime-guidance'
const RUNTIME_COPY = 'deps-js-runtime-copy-link-btn'
const ESPEAK_COPY = 'tts-espeak-copy-link-btn'
const JSON_HEADERS = { 'Content-Type': 'application/json' }

const here = dirname(fileURLToPath(import.meta.url))
const settingsDir = resolve(here, '../../src/renderer/src/features/settings')
const PIECE_PATH = '../../src/renderer/src/features/settings/CopyLinkGuidance.tsx'

type CopyLinkGuidanceProps = { text: string; url: string; guidanceTestId: string; copyTestId: string }
type PieceModule = { CopyLinkGuidance?: ComponentType<CopyLinkGuidanceProps> }

const pieceLoaders = import.meta.glob<PieceModule>(
  '../../src/renderer/src/features/settings/CopyLinkGuidance.tsx',
)

async function loadPiece(): Promise<ComponentType<CopyLinkGuidanceProps>> {
  const load = pieceLoaders[PIECE_PATH]
  expect(load, 'CopyLinkGuidance.tsx exists').toBeTypeOf('function')
  const mod = load ? await load() : {}
  expect(typeof mod.CopyLinkGuidance, 'CopyLinkGuidance.tsx exports CopyLinkGuidance').toBe('function')
  return mod.CopyLinkGuidance as ComponentType<CopyLinkGuidanceProps>
}

type JsRuntime = {
  available: boolean
  name: string | null
  path: string | null
  version: string | null
  source: 'setting' | 'bundled' | 'path' | null
  solver: boolean
}

const FOUND: JsRuntime = {
  available: true,
  name: 'deno',
  path: 'C:/rt/deno/deno.exe',
  version: '2.9.8',
  source: 'bundled',
  solver: true,
}
const NONE: JsRuntime = { available: false, name: null, path: null, version: null, source: null, solver: true }

let writeClipboardText: ReturnType<typeof vi.fn>
let client: QueryClient

function mockApi(): void {
  writeClipboardText = vi.fn(async () => undefined)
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
    writeClipboardText,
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
}

/** The fetch mock shape of settings-runtime.test.ts:98-103, read-only. */
function installFetch(runtime: JsRuntime): void {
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
        js_runtime: runtime,
      })
    }
    if (url.includes('/settings/')) return json({})
    return new Response(JSON.stringify({ error: { message: 'unexpected' } }), { status: 422 })
  })
  vi.stubGlobal('fetch', fetchMock)
  window.fetch = fetchMock as typeof window.fetch
}

async function renderRuntimeRow(runtime: JsRuntime): Promise<HTMLElement> {
  installFetch(runtime)
  // Setup repair (D-1628): a second render in one test must not show the first render's cached
  // dependencies while its own refetch is in flight, so each render starts from an empty cache.
  client.clear()
  render(createElement(QueryClientProvider, { client }, createElement(SettingsPage)))
  await vi.waitFor(() => {
    expect(screen.queryByTestId(RUNTIME_ROW), RUNTIME_ROW).not.toBeNull()
  })
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, 0))
  })
  return screen.getByTestId(RUNTIME_ROW)
}

beforeEach(() => {
  client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } })
  mockApi()
})

afterEach(() => {
  cleanup()
  client.clear()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('MEU-175 DEV_RUNTIME_GUIDANCE in the missing runtime row', () => {
  it('AC-175.5 the missing row names tools/fetch_deno_windows.ps1', async () => {
    const missing = await renderRuntimeRow(NONE)
    const text = missing.textContent ?? ''
    expect(text, 'the dev sentence').toContain(DEV_SENTENCE)
    expect(text.indexOf(DEV_SENTENCE), 'the dev sentence follows the two existing ones').toBeGreaterThan(
      text.indexOf('install Deno 2.3 or later'),
    )
    cleanup()

    const found = await renderRuntimeRow(FOUND)
    expect(found.textContent ?? '', 'an available runtime has no dev sentence').not.toContain(DEV_SENTENCE)
  })
})

describe('MEU-176 DENO_LINK_WHEN_MISSING', () => {
  it('AC-176.1 the missing row shows the Deno releases URL and a Copy link button', async () => {
    const missing = await renderRuntimeRow(NONE)
    const guidance = within(missing).queryByTestId(RUNTIME_GUIDANCE)
    expect(guidance, RUNTIME_GUIDANCE).not.toBeNull()
    const url = within(guidance as HTMLElement).queryByText(DENO_URL)
    expect(url, 'the URL as text').not.toBeNull()
    expect(url?.className ?? '', 'the URL is select-all').toContain('select-all')
    const copy = within(missing).queryByTestId(RUNTIME_COPY)
    expect(copy, RUNTIME_COPY).not.toBeNull()
    expect(copy?.textContent, 'the button text').toBe('Copy link')
    cleanup()

    const found = await renderRuntimeRow(FOUND)
    expect(within(found).queryByTestId(RUNTIME_GUIDANCE), 'no guidance when available').toBeNull()
    expect(within(found).queryByTestId(RUNTIME_COPY), 'no Copy link when available').toBeNull()
    expect(found.textContent ?? '', 'no URL when available').not.toContain(DENO_URL)
  })

  it('AC-176.2 Copy link copies exactly the URL and opens nothing', async () => {
    const open = vi.spyOn(window, 'open').mockImplementation(() => null)
    const missing = await renderRuntimeRow(NONE)
    const copy = within(missing).queryByTestId(RUNTIME_COPY)
    expect(copy, RUNTIME_COPY).not.toBeNull()
    fireEvent.click(copy as HTMLElement)
    expect(writeClipboardText, 'one copy').toHaveBeenCalledTimes(1)
    expect(writeClipboardText).toHaveBeenCalledWith(DENO_URL)
    expect(missing.querySelector('a[href]'), 'no link element in the row').toBeNull()
    expect(open, 'window.open is never called').not.toHaveBeenCalled()
  })
})

describe('MEU-176 COPY_LINK_GUIDANCE', () => {
  it('AC-176.3 both rows render CopyLinkGuidance and the eSpeak ids stay literal', async () => {
    const CopyLinkGuidance = await loadPiece()
    render(
      createElement(CopyLinkGuidance, {
        text: 'Get it from:',
        url: 'https://example.invalid/releases',
        guidanceTestId: 'piece-guidance',
        copyTestId: 'piece-copy',
      }),
    )
    const guidance = screen.getByTestId('piece-guidance')
    expect(guidance.textContent ?? '').toContain('Get it from:')
    expect(within(guidance).getByText('https://example.invalid/releases').className).toContain('select-all')
    fireEvent.click(screen.getByTestId('piece-copy'))
    expect(writeClipboardText).toHaveBeenCalledWith('https://example.invalid/releases')

    const source = readFileSync(resolve(settingsDir, 'SettingsPage.tsx'), 'utf8')
    expect(source, 'SettingsPage imports the piece').toMatch(/from '\.\/CopyLinkGuidance'/)
    expect(source.match(/<CopyLinkGuidance\b/g)?.length ?? 0, 'both rows render the piece').toBe(2)
    expect(source, 'the eSpeak id is a literal').toContain(`"${ESPEAK_COPY}"`)
    expect(source, 'the eSpeak guidance id is a literal').toContain('"tts-espeak-guidance"')
    expect(source, 'the runtime id is a literal').toContain(`"${RUNTIME_COPY}"`)
    expect(source, 'the runtime guidance id is a literal').toContain(`"${RUNTIME_GUIDANCE}"`)
    for (const banned of ['href=', 'window.open', 'openExternal']) {
      expect(source, `no ${banned} in SettingsPage`).not.toContain(banned)
    }
  })
})
