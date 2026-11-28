import { useEffect } from 'react'

import { createHeldRequest, currentRoute, navigateShell } from '../../lib/shell-nav'

/** The cancelable event a mounted `SettingsPage` takes to reveal the Updates card. */
export const OPEN_UPDATES_EVENT = 'av-kit:settings:open-updates'

const SETTINGS_ROUTE = '/settings'

/** One outstanding request, kept while Settings is the route (HELD_REQUEST, MEU-158). */
const openHold = createHeldRequest((key) => currentRoute() === key)

/**
 * MEU-179 `OPEN_UPDATES`: open Settings at the Updates card. A mounted `SettingsPage` takes the
 * event; when none does (the push came from another page), the request is held until Settings
 * mounts, and a route change away from Settings first drops it.
 */
export function requestOpenUpdates(): void {
  const token = openHold.begin(SETTINGS_ROUTE)
  if (token === null) {
    return
  }
  if (currentRoute() !== SETTINGS_ROUTE) {
    navigateShell(SETTINGS_ROUTE)
  }
  const unreceived = window.dispatchEvent(new CustomEvent(OPEN_UPDATES_EVENT, { cancelable: true }))
  openHold.settle(token, unreceived)
}

/** Whether a request is held for Settings; it is cleared, so `SettingsPage` reveals Updates once. */
export function takeHeldOpenUpdates(): boolean {
  return openHold.take(SETTINGS_ROUTE)
}

/** Listens for the menu's Check for updates push (`menu-open-updates`) for the app's lifetime. */
export function useMenuOpenUpdates(): void {
  useEffect(() => window.api.onMenuOpenUpdates?.(requestOpenUpdates), [])
}
