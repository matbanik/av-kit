/**
 * MEU-177 (Session 108) the Downloader's add status sits between the options row and the Advanced
 * button (`STATUS_PLACE`, Mat 2026-11-28), on the real app with a fresh scratch root per launch
 * (`launchIsolated`):
 *
 * - `AC-177.3`: at 1280 x 800, with Advanced collapsed and then expanded, an Add with the URL empty
 *   shows the error in the status slot, whose top is at or below the options row's bottom and whose
 *   bottom is at or above `add-advanced-toggle`'s top.
 * - `AC-177.4`: the same at 700 x 650.
 *
 * The slot is found as the parent of `add-status`, the options row as the form child that holds
 * `quality-select`. Every box is read in one `evaluate`, and each test's first assertion is a plain
 * `expect` on a value read once, so a Red run against the unchanged page (the slot after the form)
 * fails by assertion and never by a timeout. No expect carries a custom message.
 */

import { expect, test, type Page } from '@playwright/test'

import { launchIsolated, openFeature } from '../help-shots/stage'

const TEST_TIMEOUT_MS = 300_000
const SETTLE_MS = 300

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

type Place = {
  slotTop: number
  slotBottom: number
  optionsBottom: number
  toggleTop: number
  bannerInSlot: boolean
}

/** The slot, the options row and the Advanced toggle, read once; a missing element reads NaN. */
async function place(page: Page): Promise<Place> {
  await page.waitForTimeout(SETTLE_MS)
  return page.evaluate(() => {
    const root = document.querySelector('[data-testid="downloader-page"]')
    const form = root?.querySelector('form') ?? null
    const slot = root?.querySelector('[data-testid="add-status"]')?.parentElement ?? null
    const options = form
      ? ([...form.children].find((child) => child.querySelector('[data-testid="quality-select"]')) ?? null)
      : null
    const toggle = root?.querySelector('[data-testid="add-advanced-toggle"]') ?? null
    const banner = root?.querySelector('[data-testid="error-banner"]') ?? null
    const rect = (el: Element | null) => el?.getBoundingClientRect() ?? null
    const s = rect(slot)
    const o = rect(options)
    const t = rect(toggle)
    return {
      slotTop: s?.top ?? Number.NaN,
      slotBottom: s?.bottom ?? Number.NaN,
      optionsBottom: o?.bottom ?? Number.NaN,
      toggleTop: t?.top ?? Number.NaN,
      bannerInSlot: slot !== null && banner !== null && slot.contains(banner),
    }
  })
}

function expectBetween(p: Place): void {
  expect(p.slotBottom).toBeLessThanOrEqual(p.toggleTop)
  expect(p.slotTop).toBeGreaterThanOrEqual(p.optionsBottom)
  expect(p.bannerInSlot).toBe(true)
}

/** An Add with the URL empty; the error shows in the status slot. */
async function addEmpty(page: Page): Promise<void> {
  await expect(page.getByTestId('url-input')).toHaveValue('')
  await page.getByTestId('add-btn').click()
  await page.getByTestId('error-banner').waitFor({ state: 'visible', timeout: 10_000 })
}

async function checkWidth(width: number, height: number): Promise<void> {
  const page = await launch()
  await openFeature(page, 'downloader')
  await page.setViewportSize({ width, height })
  await addEmpty(page)
  const collapsed = await place(page)
  expectBetween(collapsed)
  await page.getByTestId('add-advanced-toggle').click()
  const expanded = await place(page)
  expectBetween(expanded)
}

test('AC-177.3 at 1280x800 the add status sits between the options row and Advanced, collapsed and expanded', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  await checkWidth(1280, 800)
})

test('AC-177.4 at 700x650 the add status sits between the options row and Advanced, collapsed and expanded', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  await checkWidth(700, 650)
})
