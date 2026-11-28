// Session 107 (MEU-179): the window's application menu (APP_MENU_TEMPLATE, MENU_CHECK, MENU_ABOUT).
// The menu is read and clicked in the main process through `app.evaluate`; About records its
// dialog in `globalThis.__AVKIT_E2E_MENU__` because launchElectron sets AVKIT_E2E=1. No
// AVKIT_E2E_UPDATE_FEED is set, so the update controller is the unpackaged, disabled one.
// Each evaluate returns a value instead of throwing, so a missing item fails by assertion.
import { mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

import { expect, test, type ElectronApplication, type Page } from '@playwright/test'

import { launchElectron } from './electron-app'

async function launchApp(): Promise<ElectronApplication> {
  return launchElectron({
    env: { AVKIT_APP_DATA: mkdtempSync(join(tmpdir(), 'avkit-e2e-app-menu-')) },
  })
}

/** Settings reads answered in the renderer, so Settings renders without a backend (settings.test.ts seam shape). */
async function installSettingsSeam(page: Page): Promise<void> {
  await page.addInitScript(() => {
    window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
      const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
      const method = (init?.method ?? 'GET').toUpperCase()
      const json = (payload: unknown, status = 200) =>
        new Response(JSON.stringify(payload), { status, headers: { 'Content-Type': 'application/json' } })
      if (method === 'GET') {
        if (url.includes('/settings/downloader')) return json({ path: 'C:/Downloads/av-kit', quality: '1080p' })
        if (url.includes('/settings/transcript')) return json({ output_dir: 'C:/Transcripts' })
        if (url.includes('/settings/tts')) return json({ models_directory: 'C:/models', chunk_max_chars: 250 })
        if (url.includes('/settings/app')) {
          return json({ log_level: 'INFO', log_to_file: false, console_visible: true, update_interval: 'weekly' })
        }
        if (url.includes('/settings/ui')) return json({ theme: 'dark' })
        if (url.includes('/settings/converter')) {
          return json({ output_dir: '~/Videos/av-kit', default_preset: 'balanced', skip_existing: true, gpu_preference: 'auto' })
        }
        if (url.includes('/settings/capture')) {
          return json({ inbox_dir: '~/Pictures/av-kit', hotkey: 'F2', copy_to_clipboard: false, close_to_tray: true })
        }
        if (url.includes('/health/dependencies')) {
          return json({
            yt_dlp: { available: true, version: '2026.05.15', path: 'C:/bin/yt-dlp.exe' },
            ffmpeg: { available: true, version: '7.1.2', path: 'C:/bin/ffmpeg.exe', ffprobe_available: true },
          })
        }
      }
      return json({ error: { code: 'E2E', message: 'unexpected' } }, 599)
    }
  })
  await page.reload()
  await page.getByTestId('app-shell').waitFor()
}

test('AC-179.8 the menu has the four roles and the two Help items', async () => {
  const app = await launchApp()
  try {
    await app.firstWindow()
    const menu = await app.evaluate(({ Menu }) => {
      const items = Menu.getApplicationMenu()?.items ?? []
      const help = items.find((item) => (item.role ?? '').toLowerCase() === 'help')
      return {
        roles: items.map((item) => (item.role ?? '').toLowerCase()),
        help: (help?.submenu?.items ?? []).map((item) => [item.id, item.label]),
      }
    })
    expect(menu.roles, 'the top-level roles').toEqual(['filemenu', 'editmenu', 'viewmenu', 'windowmenu', 'help'])
    expect(menu.help, 'the Help items').toEqual([
      ['about-av-kit', 'About av-kit'],
      ['check-for-updates', 'Check for updates'],
    ])
  } finally {
    await app.close()
  }
})

test('AC-179.8 Check for updates opens Settings at a disabled Updates card', async () => {
  const app = await launchApp()
  try {
    const page = await app.firstWindow()
    await installSettingsSeam(page)
    await expect(page.getByTestId('settings-page'), 'the run starts away from Settings').toHaveCount(0)
    const clicked = await app.evaluate(({ Menu }) => {
      const item = Menu.getApplicationMenu()?.getMenuItemById('check-for-updates')
      if (!item) return false
      item.click()
      return true
    })
    expect(clicked, 'the menu has check-for-updates').toBe(true)
    await expect(page.getByTestId('settings-page')).toBeVisible()
    const card = page.getByTestId('updates-settings')
    await expect(card).toBeInViewport()
    await expect(card).toContainText('Updates run in the installed app')
    await expect(page.getByTestId('settings-update-check')).toBeDisabled()
    const state = await page.evaluate(async () => {
      const api = (window as unknown as { api: { updateGetState?: () => Promise<unknown> } }).api
      const got = (await api.updateGetState?.()) as { state?: string } | undefined
      return got?.state ?? null
    })
    expect(state, 'the controller stays disabled').toBe('disabled')
  } finally {
    await app.close()
  }
})

test('AC-179.8 About records av-kit and its version', async () => {
  const app = await launchApp()
  try {
    await app.firstWindow()
    const clicked = await app.evaluate(({ Menu }) => {
      const item = Menu.getApplicationMenu()?.getMenuItemById('about-av-kit')
      if (!item) return false
      item.click()
      return true
    })
    expect(clicked, 'the menu has about-av-kit').toBe(true)
    const version = await app.evaluate(({ app: electronApp }) => electronApp.getVersion())
    const aboutCalls = () =>
      app.evaluate(() => {
        const hook = (globalThis as { __AVKIT_E2E_MENU__?: { aboutCalls: unknown[] } }).__AVKIT_E2E_MENU__
        return hook?.aboutCalls ?? []
      })
    await expect.poll(aboutCalls, { message: 'one recorded About', timeout: 5_000 }).toHaveLength(1)
    expect((await aboutCalls())[0]).toEqual(expect.objectContaining({ message: 'av-kit', detail: `Version ${version}` }))
  } finally {
    await app.close()
  }
})
