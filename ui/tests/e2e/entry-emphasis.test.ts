/**
 * MEU-171 (Session 105) entry emphasis on the real app, one fresh scratch root per launch
 * (`launchIsolated`, DEMO_STAGE F2), in the dark and the light theme:
 *
 * - `AC-171.7`: the Download URL row sits on the emphasis surface with the edge colour, and holds
 *   the URL field and Add but not Quality.
 * - `AC-171.8`: the same for the Transcript channel row, with the channel field and Add.
 * - `AC-171.9 <page>`: that page's help card sits on the emphasis surface.
 *
 * Each test's first assertion reads `--color-emphasis` once from the root's computed style, so a
 * Red run against the unchanged app fails by assertion and never by a timeout. A computed colour is
 * compared with a probe element painted with the token, never with a hex value. No expect carries
 * a custom message: the Red receipt must carry Playwright's `Error: expect(` line.
 */

import { expect, test, type Locator, type Page } from '@playwright/test'

import { FEATURE_PAGES, HELP_FEATURES, launchIsolated, openFeature } from '../help-shots/stage'
import { DOWNLOAD_URL_SECTION, TRANSCRIPT_CHANNEL_SECTION } from './test-ids'

const TEST_TIMEOUT_MS = 300_000
const HEX = /^#[0-9a-fA-F]{6}$/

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

async function computed(target: Locator, property: 'backgroundColor' | 'borderTopColor'): Promise<string> {
  return target.evaluate((el, prop) => getComputedStyle(el)[prop as 'backgroundColor' | 'borderTopColor'], property)
}

type Colours = { surface: string; edge: string; page: string }

async function colours(page: Page): Promise<Colours> {
  return {
    surface: await probe(page, 'background: var(--color-emphasis)', 'backgroundColor'),
    edge: await probe(page, 'border: 1px solid var(--color-emphasis-edge)', 'borderTopColor'),
    page: await probe(page, 'background: var(--color-bg)', 'backgroundColor'),
  }
}

async function expectEntryRow(
  page: Page,
  pageId: string,
  sectionId: string,
  inside: readonly string[],
  outside: readonly string[],
): Promise<void> {
  for (const dark of [true, false]) {
    await setDark(page, dark)
    expect(await token(page, '--color-emphasis')).toMatch(HEX)
    const section = page.getByTestId(pageId).getByTestId(sectionId)
    expect(await section.count()).toBe(1)
    const want = await colours(page)
    expect(await computed(section, 'backgroundColor')).toBe(want.surface)
    expect(want.surface).not.toBe(want.page)
    expect(await computed(section, 'borderTopColor')).toBe(want.edge)
    for (const id of inside) expect(await section.getByTestId(id).count()).toBe(1)
    for (const id of outside) expect(await section.getByTestId(id).count()).toBe(0)
  }
}

test('AC-171.7 the Download URL row sits on the emphasis surface in both themes', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  await openFeature(page, 'downloader')
  await expectEntryRow(
    page,
    FEATURE_PAGES.downloader.page,
    DOWNLOAD_URL_SECTION,
    ['url-input', 'add-btn'],
    ['quality-select'],
  )
})

test('AC-171.8 the Transcript channel row sits on the emphasis surface in both themes', async () => {
  test.setTimeout(TEST_TIMEOUT_MS)
  const page = await launch()
  await openFeature(page, 'transcript')
  await expectEntryRow(
    page,
    FEATURE_PAGES.transcript.page,
    TRANSCRIPT_CHANNEL_SECTION,
    ['channel-input', 'add-btn'],
    [],
  )
})

for (const feature of HELP_FEATURES) {
  test(`AC-171.9 ${feature} the help card sits on the emphasis surface in both themes`, async () => {
    test.setTimeout(TEST_TIMEOUT_MS)
    const page = await launch()
    await openFeature(page, feature)
    for (const dark of [true, false]) {
      await setDark(page, dark)
      expect(await token(page, '--color-emphasis')).toMatch(HEX)
      const card = page.getByTestId(FEATURE_PAGES[feature].page).getByTestId('help-card')
      expect(await card.count()).toBe(1)
      const want = await colours(page)
      expect(await computed(card, 'backgroundColor')).toBe(want.surface)
      expect(want.surface).not.toBe(want.page)
    }
  })
}
