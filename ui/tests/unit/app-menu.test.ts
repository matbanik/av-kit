import { createHash } from 'node:crypto'
import { readdirSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import type { BrowserWindow, MenuItemConstructorOptions } from 'electron'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { CHORD_TABLE } from './fixtures/chord-table'

// Session 107 (MEU-179): the window's application menu gains Help with About av-kit and Check for
// updates (APP_MENU_TEMPLATE, MENU_CHECK, MENU_ABOUT, TRAY_UNCHANGED). `app-menu.ts` is loaded by
// a dynamic import inside each test and its exports are asserted first, so before Green every
// case fails by assertion and not by an import error.

const fakes = vi.hoisted(() => {
  type Template = unknown[]
  const built: { template: Template }[] = []
  const applied: unknown[] = []
  const Menu = {
    buildFromTemplate: (template: Template): { template: Template } => {
      const menu = { template }
      built.push(menu)
      return menu
    },
    setApplicationMenu: (menu: unknown): void => {
      applied.push(menu)
    },
  }
  const dialogCalls: unknown[][] = []
  const dialog = {
    showMessageBox: (...args: unknown[]): Promise<{ response: number }> => {
      dialogCalls.push(args)
      return Promise.resolve({ response: 0 })
    },
  }
  const app = { getVersion: (): string => '9.9.9' }
  return { Menu, built, applied, dialog, dialogCalls, app }
})

vi.mock('electron', async (importOriginal) => ({
  ...(await importOriginal<Record<string, unknown>>()),
  Menu: fakes.Menu,
  dialog: fakes.dialog,
  app: fakes.app,
}))

const MODULE = '../../src/main/app-menu'
const here = dirname(fileURLToPath(import.meta.url))
const uiRoot = resolve(here, '../..')
const repoRoot = resolve(uiRoot, '..')
const SCOPE_JSON = 'docs/execution/plans/2026-11-28-runtime-and-app-menu/baseline-scope.json'

type Item = MenuItemConstructorOptions
type Handlers = { onAbout: () => void; onCheckForUpdates: () => void }
type UpdaterFake = { check: () => Promise<unknown>; getState: () => { state: string } }
type AppMenuDeps = { window: BrowserWindow; updater: () => UpdaterFake | undefined }
type AppMenuModule = {
  buildAppMenuTemplate: (handlers: Handlers) => Item[]
  installAppMenu: (menu: typeof fakes.Menu, deps: AppMenuDeps) => void
}
type MenuHook = { __AVKIT_E2E_MENU__?: { aboutCalls: unknown[] } }

async function loadAppMenu(): Promise<AppMenuModule> {
  const mod = (await import(MODULE).catch(() => ({}))) as Record<string, unknown>
  expect(typeof mod.buildAppMenuTemplate, 'app-menu exports buildAppMenuTemplate').toBe('function')
  expect(typeof mod.installAppMenu, 'app-menu exports installAppMenu').toBe('function')
  return mod as unknown as AppMenuModule
}

function fakeWindow(minimized: boolean): { window: BrowserWindow; calls: string[] } {
  const calls: string[] = []
  let isMin = minimized
  const window = {
    isMinimized: (): boolean => isMin,
    restore: (): void => {
      calls.push('restore')
      isMin = false
    },
    show: (): void => {
      calls.push('show')
    },
    focus: (): void => {
      calls.push('focus')
    },
    webContents: {
      send: (channel: string, ...args: unknown[]): void => {
        calls.push(`send:${channel}:${args.length}`)
      },
    },
  }
  return { window: window as unknown as BrowserWindow, calls }
}

function fakeUpdater(state: 'idle' | 'disabled', calls: string[]): UpdaterFake & { runs: number } {
  const fake = {
    runs: 0,
    check: async () => {
      calls.push('check')
      if (state !== 'disabled') fake.runs += 1
      return { state }
    },
    getState: () => ({ state }),
  }
  return fake
}

function helpItems(template: Item[]): Item[] {
  const help = template.find((entry) => entry.role === 'help')
  return Array.isArray(help?.submenu) ? help.submenu : []
}

function helpItem(template: Item[], id: string): Item | undefined {
  return helpItems(template).find((entry) => entry.id === id)
}

/** Every accelerator in a template, depth first. */
function acceleratorsIn(template: Item[]): string[] {
  const found: string[] = []
  for (const entry of template) {
    if (typeof entry.accelerator === 'string') found.push(entry.accelerator)
    if (Array.isArray(entry.submenu)) found.push(...acceleratorsIn(entry.submenu))
  }
  return found
}

/** The app chords (CHORD_TABLE plus F1) a template names. */
function appChordsIn(template: Item[]): string[] {
  const chords = new Set([...CHORD_TABLE.map(([, chord]) => chord.toLowerCase()), 'f1'])
  return acceleratorsIn(template).filter((accelerator) => chords.has(accelerator.toLowerCase()))
}

async function installed(mod: AppMenuModule, deps: AppMenuDeps): Promise<Item[]> {
  mod.installAppMenu(fakes.Menu, deps)
  expect(fakes.built.length, 'one built menu').toBe(1)
  return fakes.built[0]?.template as Item[]
}

async function settle(): Promise<void> {
  await new Promise((resolve) => setTimeout(resolve, 0))
}

beforeEach(() => {
  fakes.built.length = 0
  fakes.applied.length = 0
  fakes.dialogCalls.length = 0
  delete (globalThis as MenuHook).__AVKIT_E2E_MENU__
})

afterEach(() => {
  vi.unstubAllEnvs()
  delete (globalThis as MenuHook).__AVKIT_E2E_MENU__
})

describe('MEU-179 APP_MENU_TEMPLATE', () => {
  it('AC-179.1 the template is the four roles then Help with About av-kit and Check for updates', async () => {
    const mod = await loadAppMenu()
    const onAbout = vi.fn()
    const onCheckForUpdates = vi.fn()
    const template = mod.buildAppMenuTemplate({ onAbout, onCheckForUpdates })
    expect(template.map((entry) => entry.role)).toEqual(['fileMenu', 'editMenu', 'viewMenu', 'windowMenu', 'help'])
    expect(helpItems(template).map((entry) => [entry.id, entry.label])).toEqual([
      ['about-av-kit', 'About av-kit'],
      ['check-for-updates', 'Check for updates'],
    ])
    helpItem(template, 'about-av-kit')?.click?.(undefined as never, undefined, undefined as never)
    expect(onAbout).toHaveBeenCalledTimes(1)
    expect(onCheckForUpdates).not.toHaveBeenCalled()
    helpItem(template, 'check-for-updates')?.click?.(undefined as never, undefined, undefined as never)
    expect(onCheckForUpdates).toHaveBeenCalledTimes(1)

    const { window } = fakeWindow(false)
    const menuTemplate = await installed(mod, { window, updater: () => undefined })
    expect(menuTemplate.map((entry) => entry.role)).toEqual(['fileMenu', 'editMenu', 'viewMenu', 'windowMenu', 'help'])
    expect(fakes.applied, 'setApplicationMenu once with the built menu').toEqual([fakes.built[0]])
  })

  it('AC-179.2 no Help item takes an accelerator or an app chord', async () => {
    const mod = await loadAppMenu()
    const template = mod.buildAppMenuTemplate({ onAbout: () => undefined, onCheckForUpdates: () => undefined })
    expect(helpItems(template), 'Help has two items').toHaveLength(2)
    for (const entry of helpItems(template)) {
      expect('accelerator' in entry, `${String(entry.id)} has no accelerator`).toBe(false)
    }
    expect(appChordsIn(template), 'no app chord in the template').toEqual([])
    const withF1: Item[] = [{ role: 'help', submenu: [{ id: 'x', label: 'X', accelerator: 'F1' }] }]
    expect(appChordsIn(withF1), 'the helper refuses F1').toEqual(['F1'])
  })
})

describe('MEU-179 MENU_CHECK', () => {
  it('AC-179.3 Check for updates shows the window, sends menu-open-updates once, then calls check once', async () => {
    const mod = await loadAppMenu()
    const win = fakeWindow(true)
    const updater = fakeUpdater('idle', win.calls)
    const template = await installed(mod, { window: win.window, updater: () => updater })
    const check = helpItem(template, 'check-for-updates')
    expect(check, 'check-for-updates').toBeDefined()
    expect(check?.enabled, 'always enabled').not.toBe(false)
    check?.click?.(undefined as never, undefined, undefined as never)
    await settle()
    expect(win.calls).toEqual(['restore', 'show', 'focus', 'send:menu-open-updates:0', 'check'])
    expect(updater.runs).toBe(1)

    fakes.built.length = 0
    const disabledWin = fakeWindow(false)
    const disabled = fakeUpdater('disabled', disabledWin.calls)
    const disabledTemplate = await installed(mod, { window: disabledWin.window, updater: () => disabled })
    helpItem(disabledTemplate, 'check-for-updates')?.click?.(undefined as never, undefined, undefined as never)
    await settle()
    expect(disabledWin.calls).toEqual(['show', 'focus', 'send:menu-open-updates:0', 'check'])
    expect(disabled.getState().state, 'a disabled controller stays disabled').toBe('disabled')
    expect(disabled.runs, 'a disabled controller runs no check').toBe(0)

    fakes.built.length = 0
    const bareWin = fakeWindow(false)
    const bareTemplate = await installed(mod, { window: bareWin.window, updater: () => undefined })
    expect(() =>
      helpItem(bareTemplate, 'check-for-updates')?.click?.(undefined as never, undefined, undefined as never),
    ).not.toThrow()
    await settle()
    expect(bareWin.calls, 'with no controller it still sends').toEqual(['show', 'focus', 'send:menu-open-updates:0'])
  })
})

describe('MEU-179 MENU_ABOUT', () => {
  it('AC-179.4 About shows av-kit and its version, and only records under AVKIT_E2E', async () => {
    const mod = await loadAppMenu()
    const want = { type: 'info', title: 'About av-kit', message: 'av-kit', detail: 'Version 9.9.9', buttons: ['OK'] }

    vi.stubEnv('AVKIT_E2E', '')
    const win = fakeWindow(false)
    const template = await installed(mod, { window: win.window, updater: () => undefined })
    expect((globalThis as MenuHook).__AVKIT_E2E_MENU__, 'no hook outside E2E').toBeUndefined()
    helpItem(template, 'about-av-kit')?.click?.(undefined as never, undefined, undefined as never)
    await settle()
    expect(fakes.dialogCalls).toEqual([[win.window, want]])

    fakes.built.length = 0
    fakes.dialogCalls.length = 0
    vi.stubEnv('AVKIT_E2E', '1')
    const e2eTemplate = await installed(mod, { window: win.window, updater: () => undefined })
    helpItem(e2eTemplate, 'about-av-kit')?.click?.(undefined as never, undefined, undefined as never)
    await settle()
    expect(fakes.dialogCalls, 'no dialog under AVKIT_E2E').toEqual([])
    expect((globalThis as MenuHook).__AVKIT_E2E_MENU__?.aboutCalls).toEqual([want])
  })
})

describe('MEU-179 TRAY_UNCHANGED and the install site', () => {
  it('AC-179.7 index.ts installs the menu once after the main window and the tray file is unchanged', async () => {
    await loadAppMenu()
    const index = readFileSync(join(uiRoot, 'src/main/index.ts'), 'utf8')
    const calls = index.match(/\binstallAppMenu\(/g) ?? []
    expect(calls.length, 'one installAppMenu call in index.ts').toBe(1)
    const created = index.indexOf('mainWindow = window')
    expect(created, 'mainWindow = window').toBeGreaterThan(-1)
    expect(index.indexOf('installAppMenu('), 'installAppMenu after the main window').toBeGreaterThan(created)

    const mainDir = join(uiRoot, 'src/main')
    let setCalls = 0
    for (const name of readdirSync(mainDir).filter((file) => file.endsWith('.ts'))) {
      setCalls += (readFileSync(join(mainDir, name), 'utf8').match(/\bsetApplicationMenu\(/g) ?? []).length
    }
    expect(setCalls, 'one setApplicationMenu call in ui/src/main').toBe(1)

    const scope = JSON.parse(readFileSync(join(repoRoot, SCOPE_JSON), 'utf8')) as Record<string, unknown>
    const entry = scope['ui/src/main/capture-tray.ts'] as { sha256?: string } | string | undefined
    const baseline = typeof entry === 'string' ? entry : entry?.sha256
    expect(baseline, 'baseline-scope.json records capture-tray.ts').toMatch(/^[0-9a-f]{64}$/)
    const now = createHash('sha256').update(readFileSync(join(uiRoot, 'src/main/capture-tray.ts'))).digest('hex')
    expect(now, 'capture-tray.ts keeps its bytes').toBe(baseline)
  })
})
