/**
 * MEU-178 (Session 108) the queue controls start at the left of the Download and Convert queue
 * headers, on a line of their own with a quiet strip (`TOOLBAR_START`, `TOOLBAR_LINE`,
 * `STRIP_TOKENS`, `STRIP_RULE`; Mat 2026-11-28, D-1611, D-1660, D-1661, D-1662). Each test runs a
 * fresh app on a scratch root (`launchIsolated`):
 *
 * - `AC-178.8 <page> <theme> <width>`: `queue-toolbar-line` exists once in the queue header; its
 *   left edge equals the header row's within 1 px; `queue-toolbar`'s left edge is within 6 px of
 *   the line's; the line's top is above `queue-selection-header`'s top.
 * - `AC-178.9 <page> <width>` (guard, passes at Red): Clear finished's x differs by at most 0.5 px
 *   between an idle queue and the `Queue stops when the current job ends` state, driven as AC-155.15
 *   does in `queue-pause-feedback.test.ts`, through this spec's own fetch seam on both pages.
 * - `AC-178.10 <page> <theme>`: `--color-queue-strip` resolves to a six-digit hex; the line's
 *   computed background equals that of a probe element painted with the token and differs from the
 *   page's; its border colour equals a probe painted with `--color-queue-strip-edge`.
 *
 * Each test's first assertion is a plain `expect` on a value read once (an element count or a
 * token's value), so a Red run against the unchanged app fails by assertion and never by a timeout.
 * A computed colour is compared with a probe element painted with the token, never with a hex
 * value. The theme is set with the D-1516 wait (`bootThemeApplied`), as `entry-emphasis.test.ts`
 * does.
 */

import { expect, test, type Page } from '@playwright/test'

import { launchIsolated, openFeature, type HelpFeature } from '../help-shots/stage'
import { QUEUE_TOOLBAR_LINE } from './test-ids'

const TEST_TIMEOUT_MS = 300_000
const SETTLE_MS = 300
const HEX = /^#[0-9a-fA-F]{6}$/

const PAUSE_LABEL = 'Pause after this job'
const PAUSE_PENDING_LABEL = 'Pausing\u2026'
const PAUSE_PENDING_STATUS = 'Queue stops when the current job ends'
const PROCESSING_LABEL = 'Processing\u2026'

type Surface = {
  name: 'downloader' | 'convert'
  feature: HelpFeature
  region: string
  chip: string
  list: string
}

const SURFACES: readonly Surface[] = [
  {
    name: 'downloader',
    feature: 'downloader',
    region: 'download-queue-region',
    chip: 'processor-indicator',
    list: 'downloads',
  },
  {
    name: 'convert',
    feature: 'converter',
    region: 'convert-queue-region',
    chip: 'convert-processor',
    list: 'conversions',
  },
]

const WIDTHS = [
  { label: '1280x800', width: 1280, height: 800 },
  { label: '700x650', width: 700, height: 650 },
] as const

const THEMES = [
  { label: 'dark', dark: true },
  { label: 'light', dark: false },
] as const

/** Every close function of an app that is still open; afterEach closes them. */
const live = new Set<() => Promise<void>>()

test.afterEach(async () => {
  for (const close of [...live]) await close()
})

async function launch(): Promise<Page> {
  const isolated = await launchIsolated()
  let closed: Promise<void> | undefined
  const close = (): Promise<void> => {
    closed ??= (async () => {
      live.delete(close)
      await isolated.app.close()
    })()
    return closed
  }
  live.add(close)
  return isolated.page
}

/** The boot `GET /settings/ui` answer has been applied (D-1516), so a toggle is not undone. */
async function bootThemeApplied(page: Page): Promise<void> {
  await page.waitForFunction(() => document.documentElement.style.colorScheme !== '', undefined, {
    timeout: 120_000,
  })
}

async function setDark(page: Page, dark: boolean): Promise<void> {
  await bootThemeApplied(page)
  await page.evaluate((on) => {
    document.documentElement.classList.toggle('dark', on)
  }, dark)
}

/** The root's computed value of a custom property, trimmed. */
async function token(page: Page, name: string): Promise<string> {
  return page.evaluate(
    (prop) => getComputedStyle(document.documentElement).getPropertyValue(prop).trim(),
    name,
  )
}

/** The computed colour of `property` on a probe painted with `css` in the current theme. */
async function probe(page: Page, css: string, property: 'backgroundColor' | 'borderTopColor'): Promise<string> {
  return page.evaluate(
    ([style, prop]) => {
      const el = document.createElement('div')
      el.setAttribute('style', style)
      document.body.appendChild(el)
      const value = getComputedStyle(el)[prop as 'backgroundColor' | 'borderTopColor']
      el.remove()
      return value
    },
    [css, property] as const,
  )
}

type LinePlace = {
  lineCount: number
  lineLeft: number
  headerLeft: number
  toolbarLeft: number
  lineTop: number
  selectionTop: number
}

/** The line, the header row, the toolbar and the selection header of one queue, read once. */
async function linePlace(page: Page, surface: Surface): Promise<LinePlace> {
  await page.waitForTimeout(SETTLE_MS)
  return page.evaluate(
    ({ region, lineId }) => {
      const header = document.querySelector(`[data-testid="${region}"] [data-testid="queue-header-row"]`)
      const lines = header ? header.querySelectorAll(`[data-testid="${lineId}"]`) : []
      const line = lines[0] ?? null
      const toolbar = header?.querySelector('[data-testid="queue-toolbar"]') ?? null
      const selection = header?.querySelector('[data-testid="queue-selection-header"]') ?? null
      const rect = (el: Element | null | undefined) => el?.getBoundingClientRect() ?? null
      return {
        lineCount: lines.length,
        lineLeft: rect(line)?.left ?? Number.NaN,
        headerLeft: rect(header)?.left ?? Number.NaN,
        toolbarLeft: rect(toolbar)?.left ?? Number.NaN,
        lineTop: rect(line)?.top ?? Number.NaN,
        selectionTop: rect(selection)?.top ?? Number.NaN,
      }
    },
    { region: surface.region, lineId: QUEUE_TOOLBAR_LINE },
  )
}

for (const surface of SURFACES) {
  for (const theme of THEMES) {
    for (const size of WIDTHS) {
      test(`AC-178.8 ${surface.name} ${theme.label} ${size.label} the queue controls start the header on their own line`, async () => {
        test.setTimeout(TEST_TIMEOUT_MS)
        const page = await launch()
        await openFeature(page, surface.feature)
        await setDark(page, theme.dark)
        await page.setViewportSize({ width: size.width, height: size.height })
        const m = await linePlace(page, surface)
        expect(m.lineCount).toBe(1)
        expect(Math.abs(m.lineLeft - m.headerLeft)).toBeLessThanOrEqual(1)
        expect(Math.abs(m.toolbarLeft - m.lineLeft)).toBeLessThanOrEqual(6)
        expect(m.lineTop).toBeLessThan(m.selectionTop)
      })
    }
  }
}

for (const surface of SURFACES) {
  for (const theme of THEMES) {
    test(`AC-178.10 ${surface.name} ${theme.label} the toolbar line sits on the strip colour with its edge`, async () => {
      test.setTimeout(TEST_TIMEOUT_MS)
      const page = await launch()
      await openFeature(page, surface.feature)
      await setDark(page, theme.dark)
      expect(await token(page, '--color-queue-strip')).toMatch(HEX)
      const line = page.getByTestId(surface.region).getByTestId(QUEUE_TOOLBAR_LINE)
      expect(await line.count()).toBe(1)
      const strip = await probe(page, 'background: var(--color-queue-strip)', 'backgroundColor')
      const edge = await probe(page, 'border: 1px solid var(--color-queue-strip-edge)', 'borderTopColor')
      const pageBg = await probe(page, 'background: var(--color-bg)', 'backgroundColor')
      expect(await line.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe(strip)
      expect(strip).not.toBe(pageBg)
      expect(await line.evaluate((el) => getComputedStyle(el).borderTopColor)).toBe(edge)
    })
  }
}

// --- AC-178.9: the fixed x of Clear finished -------------------------------------------------

const DOWNLOAD_ITEM = {
  url: 'https://example.invalid/watch?v=s108',
  video_id: 's108',
  quality: '1080p',
  audio_only: false,
  audio_format: 'default',
  progress: 0,
  speed: null,
  eta: null,
  file_size: null,
  file_path: null,
  error_message: null,
  created_at: '2026-11-28T00:00:00Z',
}

const CONVERT_ITEM = {
  kind: 'compress',
  input_path: 'C:/e2e/sample.mp4',
  output_path: null,
  preset_id: 'balanced',
  cq: 25,
  scale_height: 0,
  audio_mode: 'aac_128',
  gpu_encoder: null,
  in_ms: null,
  out_ms: null,
  copy_mode: null,
  stream_index: null,
  progress: 0,
  speed: null,
  eta: null,
  file_size: null,
}

/**
 * This spec's fetch seam, in the shape of `queue-pause-feedback.test.ts` `installPauseSeam`: the
 * list read of one queue answers from in-page state (job 1 and job 2 waiting, job 3 Done, the
 * processor Idle), a pause POST is answered and keeps the processor as it is, and every other
 * request goes on to the real backend. `seamProcessing` moves job 1 to running. Installed with
 * `addInitScript` and a reload, so the page's first list read already meets it.
 */
async function installQueueSeam(page: Page, surface: Surface): Promise<void> {
  await page.addInitScript(
    ({ list, download, convert }) => {
      type Item = Record<string, unknown> & { id: string; status: string }
      const base = list === 'downloads' ? download : convert
      const named = (title: string) =>
        list === 'downloads' ? { title } : { display_name: `${title}.mp4` }
      const seam = {
        items: [
          { ...base, ...named('Q-1'), id: 'q-1', status: 'Pending', queue_position: 1 },
          { ...base, ...named('Q-2'), id: 'q-2', status: 'Pending', queue_position: 2 },
          {
            ...base,
            ...named('Q-3'),
            id: 'q-3',
            status: 'Done',
            progress: 100,
            ...(list === 'downloads' ? { file_path: 'C:/e2e/out/q-3.mp4' } : { output_path: 'C:/e2e/out/q-3.mp4' }),
            queue_position: 3,
          },
        ] as Item[],
        processor: { state: 'Idle', current_job_id: null as string | null },
        running: list === 'downloads' ? 'Downloading' : 'Processing',
      }
      ;(window as unknown as { __s108QueueSeam?: typeof seam }).__s108QueueSeam = seam
      const original = window.fetch.bind(window)
      window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
        const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
        const method = (init?.method ?? 'GET').toUpperCase()
        const path = new URL(url, window.location.href).pathname
        const json = (body: unknown, status = 200) =>
          new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
        if (list === 'downloads' && path.includes('/downloads/sabr')) {
          return json({ mode: 'inactive', source: null, checked_at: null })
        }
        if (path.endsWith(`/${list}/pause`) && method === 'POST') {
          return new Response('', { status: 202 })
        }
        if (new RegExp(`/${list}/?$`).test(path) && method === 'GET') {
          return json({ items: seam.items, processor: seam.processor })
        }
        return original(input, init)
      }
    },
    { list: surface.list, download: DOWNLOAD_ITEM, convert: CONVERT_ITEM },
  )
  await page.reload()
  await page.getByTestId('app-shell').waitFor({ timeout: 60_000 })
}

/** The seam's job 1 is running and the processor reports it. */
async function seamProcessing(page: Page): Promise<void> {
  await page.evaluate(() => {
    const seam = (window as unknown as {
      __s108QueueSeam: {
        items: { id: string; status: string; progress: number }[]
        processor: { state: string; current_job_id: string | null }
        running: string
      }
    }).__s108QueueSeam
    const first = seam.items.find((item) => item.id === 'q-1')
    if (first) {
      first.status = seam.running
      first.progress = 42
    }
    seam.processor = { state: 'Processing', current_job_id: 'q-1' }
  })
}

type ToolbarState = { id: string | null; text: string | null; disabled: boolean | null; chip: string | null }

/** The toggle's test id, text and disabled state, and the processor chip's text (null when hidden). */
async function toolbarState(page: Page, surface: Surface): Promise<ToolbarState> {
  return page.evaluate(({ region, chip }) => {
    const header = document.querySelector(`[data-testid="${region}"] [data-testid="queue-header-row"]`)
    const toggle = header?.querySelector<HTMLButtonElement>(
      '[data-testid="queue-toolbar-pause"], [data-testid="queue-toolbar-resume"]',
    )
    const chipNode = header?.querySelector<HTMLElement>(`[data-testid="${chip}"]`)
    return {
      id: toggle?.dataset.testid ?? null,
      text: toggle?.textContent?.trim() ?? null,
      disabled: toggle ? toggle.disabled : null,
      chip: !chipNode || chipNode.hidden ? null : (chipNode.textContent?.trim() ?? null),
    }
  }, surface)
}

/** Clear finished's x in the queue header; NaN when it is missing. */
async function clearFinishedX(page: Page, surface: Surface): Promise<number> {
  await page.waitForTimeout(SETTLE_MS)
  return page.evaluate((region) => {
    const clear = document.querySelector(
      `[data-testid="${region}"] [data-testid="queue-header-row"] [data-testid="queue-toolbar-clear-finished"]`,
    )
    return clear?.getBoundingClientRect().x ?? Number.NaN
  }, surface.region)
}

for (const surface of SURFACES) {
  for (const size of WIDTHS) {
    test(`AC-178.9 ${surface.name} ${size.label} Clear finished keeps its x from an idle queue to Queue stops when the current job ends`, async () => {
      test.setTimeout(TEST_TIMEOUT_MS)
      const page = await launch()
      await installQueueSeam(page, surface)
      await openFeature(page, surface.feature)
      await page.setViewportSize({ width: size.width, height: size.height })
      const header = page.getByTestId(surface.region).getByTestId('queue-header-row')
      await header.getByTestId('queue-toolbar-clear-finished').waitFor({ state: 'visible', timeout: 30_000 })
      const idle = await clearFinishedX(page, surface)

      await seamProcessing(page)
      await expect
        .poll(async () => toolbarState(page, surface), { timeout: 15_000, intervals: [250] })
        .toEqual({ id: 'queue-toolbar-pause', text: PAUSE_LABEL, disabled: false, chip: PROCESSING_LABEL })
      await header.getByTestId('queue-toolbar-pause').click()
      await expect
        .poll(async () => toolbarState(page, surface), { timeout: 10_000, intervals: [100] })
        .toEqual({ id: 'queue-toolbar-pause', text: PAUSE_PENDING_LABEL, disabled: true, chip: PAUSE_PENDING_STATUS })
      const pausing = await clearFinishedX(page, surface)

      expect(Math.abs(pausing - idle)).toBeLessThanOrEqual(0.5)
    })
  }
}
