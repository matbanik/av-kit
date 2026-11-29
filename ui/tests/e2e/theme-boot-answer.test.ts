/**
 * MEU-180 (Session 108) a late boot answer for the theme does not undo the theme the user chose
 * (`BOOT_ANSWER`, Mat 2026-11-28). The test runs a fresh app on a scratch root (`launchIsolated`)
 * with its own `window.fetch` seam for `/settings/ui`, in the shape of `settings.test.ts:50-60`:
 *
 * - the first `GET /settings/ui` rejects, so the boot hook retries after 250 ms;
 * - the second is held until the test releases it with a theme;
 * - later calls answer from the seam's stored theme, which a `PUT /settings/ui` sets;
 * - every other request goes on to the real backend.
 *
 * `AC-180.6`: with the boot answer held, a click on `theme-light-btn` in Settings makes the page
 * light; the held answer is then released as `dark`; after the hook settles the root has no `dark`
 * class and its `colorScheme` is `light`. The first assertion is a plain `expect` on the class read
 * once, so a Red run against the unchanged hook fails by assertion and never by a timeout.
 * `theme-probe.ts` does not change.
 */

import { expect, test, type Page } from '@playwright/test'

import { launchIsolated, openFeature } from '../help-shots/stage'

const TEST_TIMEOUT_MS = 300_000
/** Past the hook's handling of the released answer: one render and a microtask turn, with room. */
const SETTLE_MS = 500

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

type BootSeam = {
  gets: number
  held: boolean
  delivered: boolean
  stored: string
  release?: (theme: string) => void
}

/** Installs the seam before the page's scripts run, then reloads so the boot load meets it. */
async function installBootSeam(page: Page, stored: string): Promise<void> {
  await page.addInitScript((initial: string) => {
    const seam: BootSeam = { gets: 0, held: false, delivered: false, stored: initial }
    ;(window as unknown as { __s108Boot?: BootSeam }).__s108Boot = seam
    const original = window.fetch.bind(window)
    window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
      const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
      const method = (init?.method ?? 'GET').toUpperCase()
      const path = new URL(url, window.location.href).pathname
      if (!/\/settings\/ui\/?$/.test(path)) return original(input, init)
      const json = (body: unknown) =>
        new Response(JSON.stringify(body), { status: 200, headers: { 'Content-Type': 'application/json' } })
      if (method === 'PUT') {
        const body = typeof init?.body === 'string' && init.body.length > 0 ? JSON.parse(init.body) : {}
        if (typeof body.theme === 'string') seam.stored = body.theme
        return json({ theme: seam.stored })
      }
      if (method !== 'GET') return original(input, init)
      seam.gets += 1
      if (seam.gets === 1) throw new TypeError('Failed to fetch')
      if (seam.gets === 2) {
        seam.held = true
        return new Promise<Response>((resolve) => {
          seam.release = (theme: string) => {
            seam.delivered = true
            resolve(json({ theme }))
          }
        })
      }
      return json({ theme: seam.stored })
    }
  }, stored)
  await page.reload()
  await page.getByTestId('app-shell').waitFor({ timeout: 60_000 })
}

test('AC-180.6 a held boot answer released after the user picks Light leaves the page light', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  await installBootSeam(page, 'dark')
  await page.waitForFunction(
    () => (window as unknown as { __s108Boot?: BootSeam }).__s108Boot?.held === true,
    undefined,
    { timeout: 30_000 },
  )

  await openFeature(page, 'settings')
  await page.getByTestId('theme-light-btn').click()
  await page.waitForFunction(
    () =>
      document.documentElement.style.colorScheme === 'light' &&
      !document.documentElement.classList.contains('dark'),
    undefined,
    { timeout: 15_000 },
  )

  await page.evaluate(() => {
    ;(window as unknown as { __s108Boot: BootSeam }).__s108Boot.release?.('dark')
  })
  await page.waitForFunction(
    () => (window as unknown as { __s108Boot?: BootSeam }).__s108Boot?.delivered === true,
    undefined,
    { timeout: 10_000 },
  )
  await page.waitForTimeout(SETTLE_MS)

  const root = await page.evaluate(() => ({
    dark: document.documentElement.classList.contains('dark'),
    scheme: document.documentElement.style.colorScheme,
  }))
  expect(root.dark).toBe(false)
  expect(root.scheme).toBe('light')
})
