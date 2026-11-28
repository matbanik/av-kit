/**
 * MEU-172 (Session 105) the Downloader's Advanced control on the real app, one fresh scratch root
 * per launch (`launchIsolated`, DEMO_STAGE F2). Nothing reaches the network: no cookie test and no
 * SABR command is run, and a cookie mode change writes only the scratch settings.
 *
 * - `AC-172.7`: dark and light, the trigger is a secondary button whose computed background is
 *   painted and differs from the page's; its chevron goes `closed` to `open` on a click.
 * - `AC-172.8`: dark and light, the open panel's surface is painted with the emphasis token.
 * - `AC-172.9`: the Profile label, its hint and the browser note show in Browser mode only.
 *
 * Each test's first assertion is a plain expect on a value read once (the trigger's class, an
 * element count), so a Red run against the unchanged app fails by assertion and never by a
 * timeout. Colours are compared with a probe element painted with a token, never with a hex value.
 * No expect carries a custom message: the Red receipt must carry Playwright's `Error: expect(` line.
 */

import { expect, test, type Locator, type Page } from '@playwright/test'

import { FEATURE_PAGES, launchIsolated, openFeature } from '../help-shots/stage'
import { ADD_ADVANCED_SURFACE, COOKIE_BROWSER_NOTE, COOKIE_PROFILE_HINT } from './test-ids'

const TEST_TIMEOUT_MS = 240_000
const TRANSPARENT = 'rgba(0, 0, 0, 0)'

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
  await openFeature(isolated.page, 'downloader')
  return isolated.page
}

/**
 * Wait until the app's boot `GET /settings/ui` answer has been applied (D-1516). A fresh scratch
 * root has no stored theme mirror, so only that answer's `applyDocumentTheme` sets the root's
 * `colorScheme`. A toggle before it would be undone when a retried boot load lands late.
 */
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

/** The computed background of a probe painted with `css` in the current theme. */
async function probe(page: Page, css: string): Promise<string> {
  return page.evaluate((style) => {
    const el = document.createElement('div')
    el.setAttribute('style', style)
    document.body.appendChild(el)
    const value = getComputedStyle(el).backgroundColor
    el.remove()
    return value
  }, css)
}

async function background(target: Locator): Promise<string> {
  return target.evaluate((el) => getComputedStyle(el).backgroundColor)
}

function downloader(page: Page): Locator {
  return page.getByTestId(FEATURE_PAGES.downloader.page)
}

test('AC-172.7 Advanced is a painted secondary button with a chevron in both themes', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  const trigger = downloader(page).getByTestId('add-advanced-toggle')
  expect((await trigger.getAttribute('class')) ?? '').toContain('btn-secondary')
  const chevron = trigger.getByTestId('downloader-add-advanced-chevron')
  for (const dark of [true, false]) {
    await setDark(page, dark)
    const fill = await background(trigger)
    expect(fill).not.toBe(TRANSPARENT)
    expect(fill).not.toBe(await probe(page, 'background: var(--color-bg)'))
    expect(await chevron.count()).toBe(1)
    await expect(chevron).toHaveAttribute('data-state', 'closed')
    await trigger.click()
    await expect(chevron).toHaveAttribute('data-state', 'open')
    await trigger.click()
    await expect(chevron).toHaveAttribute('data-state', 'closed')
  }
})

test('AC-172.8 the open Advanced panel sits on the emphasis surface in both themes', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  await downloader(page).getByTestId('add-advanced-toggle').click()
  const surface = downloader(page).getByTestId(ADD_ADVANCED_SURFACE)
  expect(await surface.count()).toBe(1)
  await expect(surface).toBeVisible()
  for (const dark of [true, false]) {
    await setDark(page, dark)
    const want = await probe(page, 'background: var(--color-emphasis)')
    expect(await background(surface)).toBe(want)
    expect(want).not.toBe(await probe(page, 'background: var(--color-bg)'))
  }
})

test('AC-172.9 the Profile label, its hint and the browser note show in Browser mode only', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  const root = downloader(page)
  await root.getByTestId('add-advanced-toggle').click()
  expect(await root.getByTestId(COOKIE_PROFILE_HINT).count()).toBe(1)
  const label = root.getByLabel('Profile', { exact: true })
  const hint = root.getByTestId(COOKIE_PROFILE_HINT)
  const note = root.getByTestId(COOKIE_BROWSER_NOTE)

  await root.getByTestId('cookie-mode-browser').check()
  await expect(label).toBeVisible()
  await expect(hint).toBeVisible()
  await expect(note).toBeVisible()

  for (const mode of ['none', 'file'] as const) {
    await root.getByTestId(`cookie-mode-${mode}`).check()
    await expect(root.getByTestId(`cookie-mode-${mode}`)).toBeChecked()
    await expect(label).toBeHidden()
    await expect(hint).toBeHidden()
    await expect(note).toBeHidden()
  }
})
