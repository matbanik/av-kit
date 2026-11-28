import { app, dialog, type BrowserWindow, type Menu, type MenuItemConstructorOptions } from 'electron'

import { MENU_OPEN_UPDATES_CHANNEL } from './ipc'

/** The update controller's one call the menu makes; `AppUpdaterController` satisfies it. */
type MenuUpdater = { check: () => Promise<unknown> }

export type AppMenuHandlers = { onAbout: () => void; onCheckForUpdates: () => void }

export type AppMenuDeps = {
  window: BrowserWindow
  /** Read at click time: the controller starts after the window, and may be absent. */
  updater: () => MenuUpdater | undefined
}

type AppMenuApi = Pick<typeof Menu, 'buildFromTemplate' | 'setApplicationMenu'>

type MenuHook = { __AVKIT_E2E_MENU__?: { aboutCalls: unknown[] } }

/**
 * MEU-179 `APP_MENU_TEMPLATE`: Electron's default File, Edit, View and Window menus by role, then
 * Help with About av-kit and Check for updates. Neither Help item takes an accelerator, so no app
 * chord or F1 moves into the menu.
 */
export function buildAppMenuTemplate({ onAbout, onCheckForUpdates }: AppMenuHandlers): MenuItemConstructorOptions[] {
  return [
    { role: 'fileMenu' },
    { role: 'editMenu' },
    { role: 'viewMenu' },
    { role: 'windowMenu' },
    {
      role: 'help',
      submenu: [
        { id: 'about-av-kit', label: 'About av-kit', click: () => onAbout() },
        { id: 'check-for-updates', label: 'Check for updates', click: () => onCheckForUpdates() },
      ],
    },
  ]
}

/**
 * MEU-179 `MENU_CHECK` (D-1625): bring the main window forward, ask the renderer to open Settings
 * at the Updates card, then run the same controller call as `update-check` (D-1548). The
 * controller's own guard leaves a `disabled` or busy state unchanged; with no controller the push
 * still goes out.
 */
function checkForUpdates(deps: AppMenuDeps): void {
  const { window } = deps
  if (window.isMinimized()) {
    window.restore()
  }
  window.show()
  window.focus()
  window.webContents.send(MENU_OPEN_UPDATES_CHANNEL)
  const updater = deps.updater()
  if (updater !== undefined) {
    // runCheck reports its own failures through the controller state.
    void updater.check()
  }
}

/**
 * MEU-179 `MENU_ABOUT` (D-1624): a native message box with the app name and version. Under
 * `AVKIT_E2E=1` the options are recorded on `__AVKIT_E2E_MENU__` and nothing is shown.
 */
function showAbout(deps: AppMenuDeps): void {
  const options = {
    type: 'info' as const,
    title: 'About av-kit',
    message: 'av-kit',
    detail: `Version ${app.getVersion()}`,
    buttons: ['OK'],
  }
  const hook = (globalThis as MenuHook).__AVKIT_E2E_MENU__
  if (process.env.AVKIT_E2E === '1' && hook !== undefined) {
    hook.aboutCalls.push(options)
    return
  }
  void dialog.showMessageBox(deps.window, options)
}

/** Builds the template and sets it as the application menu, once, after the main window exists. */
export function installAppMenu(menu: AppMenuApi, deps: AppMenuDeps): void {
  if (process.env.AVKIT_E2E === '1') {
    ;(globalThis as MenuHook).__AVKIT_E2E_MENU__ = { aboutCalls: [] }
  }
  const template = buildAppMenuTemplate({
    onAbout: () => showAbout(deps),
    onCheckForUpdates: () => checkForUpdates(deps),
  })
  menu.setApplicationMenu(menu.buildFromTemplate(template))
}
