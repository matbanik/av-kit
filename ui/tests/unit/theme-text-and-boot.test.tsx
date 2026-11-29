/** @vitest-environment jsdom */

/**
 * MEU-180 (Session 108): theme text and boot, defined once in
 * docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/implementation-plan.md.
 *
 * - `MUTED_TOKEN` (AC-180.1): HelpCard's three muted places carry `text-fg-muted`.
 * - `CLASS_TOKEN_CHECK` (AC-180.2, D-1666): no class word under `ui/src/renderer/src` names a
 *   colour whose `--color-<name>` `styles.css` does not define.
 * - `ERROR_LIGHT` (AC-180.3): the light `--color-error` reads at 4.5:1 on the page, a surface and
 *   the emphasis band. The block parser, luminance and ratio are copies of
 *   `light-accent-contrast.test.ts`; every colour is read from `styles.css` at test time.
 * - `BOOT_USER_WINS` (AC-180.5): a late boot answer never overrides the theme the user picked.
 */

import { readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { act, render, renderHook, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createElement } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HelpCard } from '../../src/renderer/src/components/help/HelpCard'
import { ApiError } from '../../src/renderer/src/lib/api'
import * as theme from '../../src/renderer/src/lib/theme'

const mocks = vi.hoisted(() => ({
  apiFetch: null as null | ((path: string, init?: RequestInit) => Promise<unknown>),
  calls: [] as string[],
  logRenderer: vi.fn(),
}))

vi.mock('../../src/renderer/src/lib/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../src/renderer/src/lib/api')>()
  return {
    ...actual,
    apiFetch: (path: string, init?: RequestInit) => {
      mocks.calls.push(path)
      if (mocks.apiFetch === null) {
        return Promise.reject(new Error(`unexpected apiFetch ${path}`))
      }
      return mocks.apiFetch(path, init)
    },
  }
})

vi.mock('../../src/renderer/src/lib/renderer-log', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../src/renderer/src/lib/renderer-log')>()
  return { ...actual, logRenderer: mocks.logRenderer }
})

const here = dirname(fileURLToPath(import.meta.url))
const repoRoot = resolve(here, '../../..')
const RENDERER_SRC = resolve(repoRoot, 'ui/src/renderer/src')
const TOKEN_FILE = resolve(RENDERER_SRC, 'styles.css')
const HELP_CARD_FILE = resolve(RENDERER_SRC, 'components/help/HelpCard.tsx')

const FLOOR = 4.5

type Rgb = [number, number, number]
type Pair = [label: string, fg: Rgb, bg: Rgb]

function parseThemeBlock(css: string, opener: string): Map<string, string> {
  const start = css.indexOf(opener)
  if (start === -1) {
    throw new Error(`theme block ${opener} not found in styles.css`)
  }
  const end = css.indexOf('\n}', start)
  if (end === -1) {
    throw new Error(`theme block ${opener} is unterminated`)
  }
  const body = css.slice(start + opener.length, end)
  const map = new Map<string, string>()
  for (const match of body.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) {
    map.set(match[1], match[2].trim())
  }
  return map
}

function lightTheme(): Map<string, string> {
  return parseThemeBlock(readFileSync(TOKEN_FILE, 'utf-8'), ':root:not(.dark) {')
}

function toRgb(map: Map<string, string>, token: string): Rgb {
  const value = map.get(token)
  if (value === undefined) {
    throw new Error(`token ${token} is not defined in this theme block`)
  }
  return hexRgb(value)
}

function hexRgb(value: string): Rgb {
  const match = /^#([0-9a-fA-F]{6})$/.exec(value)
  if (match === null) {
    throw new Error(`not a plain 6-digit hex: ${value}`)
  }
  const int = Number.parseInt(match[1], 16)
  return [(int >> 16) & 0xff, (int >> 8) & 0xff, int & 0xff]
}

function luminance(rgb: Rgb): number {
  const channel = (raw: number): number => {
    const c = raw / 255
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
  }
  return 0.2126 * channel(rgb[0]) + 0.7152 * channel(rgb[1]) + 0.0722 * channel(rgb[2])
}

function ratio(a: Rgb, b: Rgb): number {
  const la = luminance(a)
  const lb = luminance(b)
  const [hi, lo] = la >= lb ? [la, lb] : [lb, la]
  return (hi + 0.05) / (lo + 0.05)
}

/** Each pair below the floor, with its ratio, so a failure names every short pair. */
function belowFloor(pairs: Pair[]): Array<{ pair: string; ratio: number }> {
  return pairs
    .map(([pair, fg, bg]) => ({ pair, ratio: ratio(fg, bg) }))
    .filter((row) => row.ratio < FLOOR)
}

// --- CLASS_TOKEN_CHECK (D-1666) ---------------------------------------------------------------

const HUES = [
  'red', 'orange', 'amber', 'yellow', 'lime', 'green', 'emerald', 'teal', 'cyan', 'sky', 'blue',
  'indigo', 'violet', 'purple', 'fuchsia', 'pink', 'rose', 'slate', 'gray', 'zinc', 'neutral',
  'stone',
]
const PALETTE_SHADE = new RegExp(`^(?:${HUES.join('|')})-(?:50|[1-9]00|950)$`)
const KEYWORDS = new Set(['transparent', 'current', 'inherit', 'white', 'black'])
const NON_COLOUR: Record<'text' | 'bg' | 'border', RegExp> = {
  text: /^(?:xs|sm|base|lg|xl|left|center|right|justify|start|end|wrap|nowrap|balance|pretty|ellipsis|clip)$/,
  bg: /^(?:none|fixed|local|scroll|cover|contain|auto|no-repeat|repeat(?:-[a-z]+)?|clip-[a-z]+|origin-[a-z]+|(?:center|top|bottom|left|right)(?:-(?:top|bottom|left|right))?)$/,
  border: /^(?:(?:x|y|t|r|b|l|s|e)(?:-(?:0|2|4|8))?|solid|dashed|dotted|double|hidden|none|collapse|separate)$/,
}
/** A string literal: "…", '…' or `…`. */
const LITERAL = /"([^"\n]*)"|'([^'\n]*)'|`([^`]*)`/g
/** A literal that is the value of an id or a label, not a class string. */
const ID_CONTEXT = /(?:data-testid|testId|id|htmlFor|aria-[a-z]+|name|key)=\{?$/
const CLASS_WORD = /(?<=^|\s|:)(text|bg|border)-([a-z][a-z0-9-]*)(?:\/\d+)?(?=$|\s)/g

function definedColourTokens(): Set<string> {
  const css = readFileSync(TOKEN_FILE, 'utf-8')
  return new Set(Array.from(css.matchAll(/--color-([a-z0-9-]+)\s*:/g), (m) => m[1]))
}

/** The class words of `source` that name a colour `tokens` lacks, each as `line: word`. */
function undefinedColourClasses(source: string, tokens: ReadonlySet<string>): string[] {
  const out: string[] = []
  for (const literal of source.matchAll(LITERAL)) {
    const start = literal.index ?? 0
    if (ID_CONTEXT.test(source.slice(Math.max(0, start - 20), start))) {
      continue
    }
    const text = literal[1] ?? literal[2] ?? literal[3] ?? ''
    for (const word of text.matchAll(CLASS_WORD)) {
      const kind = word[1] as 'text' | 'bg' | 'border'
      const name = word[2]
      if (tokens.has(name) || KEYWORDS.has(name) || NON_COLOUR[kind].test(name) || PALETTE_SHADE.test(name)) {
        continue
      }
      const line = source.slice(0, start).split('\n').length
      out.push(`${line}: ${kind}-${name}`)
    }
  }
  return out
}

function rendererSources(dir: string): string[] {
  const files: string[] = []
  for (const entry of readdirSync(dir)) {
    const path = join(dir, entry)
    if (statSync(path).isDirectory()) {
      files.push(...rendererSources(path))
    } else if (/\.tsx?$/.test(entry)) {
      files.push(path)
    }
  }
  return files.sort()
}

function scanRenderer(): string[] {
  const tokens = definedColourTokens()
  return rendererSources(RENDERER_SRC).flatMap((file) =>
    undefinedColourClasses(readFileSync(file, 'utf-8'), tokens).map(
      (hit) => `${relative(RENDERER_SRC, file).replaceAll('\\', '/')}:${hit}`,
    ),
  )
}

// --- tests ------------------------------------------------------------------------------------

beforeEach(() => {
  document.documentElement.classList.add('dark')
  document.documentElement.style.colorScheme = 'dark'
  mocks.apiFetch = null
  mocks.calls.length = 0
  mocks.logRenderer.mockReset()
  try {
    localStorage.clear()
  } catch {
    // jsdom storage is always available; the clear only resets state between tests.
  }
})

afterEach(() => {
  vi.useRealTimers()
  document.documentElement.classList.remove('dark')
  document.documentElement.style.colorScheme = ''
})

describe('MEU-180 theme text', () => {
  it('AC-180.1 HelpCard marks the hint, a topic body and the no-match line with text-fg-muted', async () => {
    localStorage.setItem('av-kit:settings-help:main:state', 'expanded')
    const user = userEvent.setup()
    await act(async () => {
      render(
        createElement(HelpCard, {
          feature: 'settings',
          tabKey: 'main',
          sections: [{ id: 'one', title: 'URL help', body: 'Paste a URL.' }],
        }),
      )
    })
    const hint = screen.getByTestId('help-quick-start-hint')
    expect(hint).toHaveClass('text-fg-muted')
    const body = screen.getByTestId('help-card').querySelector('[data-help-section="one"] p')
    expect(body).not.toBeNull()
    expect(body).toHaveClass('text-fg-muted')
    await user.type(screen.getByTestId('help-search'), 'zzzz-no-such-topic')
    const noMatch = screen.getByText('No help topics match your search.')
    expect(noMatch).toHaveClass('text-fg-muted')
    const source = readFileSync(HELP_CARD_FILE, 'utf-8')
    expect(source.match(/(?<![\w-])text-muted(?![\w-])/g) ?? []).toEqual([])
  })

  it('AC-180.2 no renderer class word names a colour that styles.css does not define', () => {
    expect(scanRenderer()).toEqual([])
    const tokens = definedColourTokens()
    expect(
      undefinedColourClasses('<p className="text-sm text-muted">x</p>\nconst c = "p-2 bg-nothing"', tokens),
    ).toEqual(['1: text-muted', '2: bg-nothing'])
  })

  it('guard: the class-token scan passes text-fg-muted, bg-accent/12 and text-xs', () => {
    const tokens = definedColourTokens()
    expect(
      undefinedColourClasses('<span className="text-fg-muted bg-accent/12 text-xs">x</span>', tokens),
    ).toEqual([])
  })

  it('AC-180.3 the light error text reads at 4.5:1 on the page, a surface and the emphasis band', () => {
    const light = lightTheme()
    const error = toRgb(light, '--color-error')
    expect(
      belowFloor([
        ['error on bg', error, toRgb(light, '--color-bg')],
        ['error on surface-0', error, toRgb(light, '--color-surface-0')],
        ['error on emphasis', error, toRgb(light, '--color-emphasis')],
      ]),
    ).toEqual([])
  })

  it('guard: the ratio helper reads #767676 on white between 4.54 and 4.55', () => {
    const grey = ratio(hexRgb('#767676'), hexRgb('#ffffff'))
    expect(grey).toBeGreaterThanOrEqual(4.54)
    expect(grey).toBeLessThan(4.55)
  })
})

describe('MEU-180 boot answer', () => {
  const FETCH_FAILED = () => new ApiError(503, 'FETCH_FAILED', 'fetch failed', null)

  async function advance(ms: number): Promise<void> {
    await act(async () => {
      await vi.advanceTimersByTimeAsync(ms)
    })
  }

  /** The first `/settings/ui` fails as a 503 FETCH_FAILED; the retry waits for `answer`. */
  function failThenHold(): { answer: (value: { theme: string }) => void } {
    let release: ((value: { theme: string }) => void) | undefined
    mocks.apiFetch = async () => {
      if (mocks.calls.length === 1) {
        throw FETCH_FAILED()
      }
      return new Promise((resolveAnswer) => {
        release = resolveAnswer
      })
    }
    return {
      answer: (value) => {
        if (release === undefined) {
          throw new Error('the retry has not started')
        }
        release(value)
      },
    }
  }

  it('AC-180.5 a late dark answer does not override the light theme the user picked', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'Date'] })
    const held = failThenHold()
    const { result } = renderHook(() => theme.useSyncDocumentTheme())
    await advance(0)
    const settledAfterFailure = result.current
    await act(async () => {
      theme.applyDocumentTheme('light')
    })
    await advance(250)
    const callsAtRetry = mocks.calls.length
    await act(async () => {
      held.answer({ theme: 'dark' })
    })
    await advance(0)
    expect(document.documentElement.classList.contains('dark')).toBe(false)
    expect(document.documentElement.style.colorScheme).toBe('light')
    expect(settledAfterFailure).toBe(true)
    expect(callsAtRetry).toBe(2)
    expect(result.current).toBe(true)
  })

  it('guard: with no user change the same late answer applies dark', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'Date'] })
    document.documentElement.classList.remove('dark')
    document.documentElement.style.colorScheme = 'light'
    const held = failThenHold()
    const { result } = renderHook(() => theme.useSyncDocumentTheme())
    await advance(0)
    expect(result.current).toBe(true)
    await advance(250)
    expect(mocks.calls).toHaveLength(2)
    await act(async () => {
      held.answer({ theme: 'dark' })
    })
    await advance(0)
    expect(document.documentElement.classList.contains('dark')).toBe(true)
    expect(document.documentElement.style.colorScheme).toBe('dark')
    expect(result.current).toBe(true)
  })
})
