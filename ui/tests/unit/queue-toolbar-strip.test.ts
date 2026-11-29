/** @vitest-environment jsdom */

/**
 * MEU-178 (Session 108): queue toolbar start, defined once in
 * docs/execution/plans/2026-11-28-queue-toolbar-and-theme-fixes/implementation-plan.md.
 *
 * - `TOOLBAR_START` (AC-178.1) and `STRIP_RULE` (AC-178.4) read the component files and
 *   `styles.css` as text.
 * - `TOOLBAR_LINE` (AC-178.2) renders `QueueHeaderRow`.
 * - `STRIP_TOKENS` (AC-178.3) and `STRIP_FLOORS` (AC-178.5) read the strip values from
 *   `styles.css`; no strip value is written here. The block parser, composite, luminance and
 *   ratio are copies of `light-accent-contrast.test.ts`.
 */

import { readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { render, screen } from '@testing-library/react'
import { createElement } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { QueueHeaderRow } from '../../src/renderer/src/components/queue/QueueHeaderRow'
import * as testIds from '../e2e/test-ids'

const here = dirname(fileURLToPath(import.meta.url))
const repoRoot = resolve(here, '../../..')
const RENDERER_SRC = resolve(repoRoot, 'ui/src/renderer/src')
const TOKEN_FILE = resolve(RENDERER_SRC, 'styles.css')
const TOOLBAR_FILE = resolve(RENDERER_SRC, 'components/queue/QueueToolbar.tsx')
const HEADER_FILE = resolve(RENDERER_SRC, 'components/queue/QueueHeaderRow.tsx')

/**
 * The line's id. Read as the literal until `ui/tests/e2e/test-ids.ts` exports
 * `QUEUE_TOOLBAR_LINE` (IDS_APPENDED); AC-178.2 checks that export in its own `expect`.
 */
const LINE_ID = 'queue-toolbar-line'
const STRIP = '--color-queue-strip'
const STRIP_EDGE = '--color-queue-strip-edge'
const THEME_OPENERS = { dark: '@theme {', light: ':root:not(.dark) {' } as const

const TEXT_FLOOR = 4.5
const EDGE_FLOOR = 3.0
const STEP_FLOOR = 1.05

type Rgb = [number, number, number]

function readText(path: string): string {
  return readFileSync(path, 'utf-8')
}

/** The body of a theme block, from its opener to the first line that is a lone `}`. */
function blockBody(css: string, opener: string): string {
  const start = css.indexOf(opener)
  if (start === -1) {
    throw new Error(`theme block ${opener} not found in styles.css`)
  }
  const end = css.indexOf('\n}', start)
  if (end === -1) {
    throw new Error(`theme block ${opener} is unterminated`)
  }
  return css.slice(start + opener.length, end)
}

function parseThemeBlock(css: string, opener: string): Map<string, string> {
  const map = new Map<string, string>()
  for (const match of blockBody(css, opener).matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) {
    map.set(match[1], match[2].trim())
  }
  return map
}

/** Each declaration of `token` in the block body, as its value. */
function declarations(body: string, token: string): string[] {
  const escaped = token.replace(/[-]/g, '\\-')
  return Array.from(body.matchAll(new RegExp(`(?<![\\w-])${escaped}\\s*:\\s*([^;]+);`, 'g')), (m) =>
    m[1].trim(),
  )
}

function isHex6(value: string | undefined): boolean {
  return value !== undefined && /^#[0-9a-fA-F]{6}$/.test(value)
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

/** Source-over composite, each channel rounded half up to 8 bits as a browser paints. */
function over(top: Rgb, alpha: number, backdrop: Rgb): Rgb {
  return [0, 1, 2].map((i) => Math.round(top[i] * alpha + backdrop[i] * (1 - alpha))) as Rgb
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

/** The hover wash's alpha, read from the toolbar's `hover:bg-neutral/N` class (`controlClasses`). */
function hoverAlpha(): number {
  const match = /(?:^|[\s'])hover:bg-neutral\/(\d+)(?=[\s'])/.exec(readText(TOOLBAR_FILE))
  if (match === null) {
    throw new Error('no hover:bg-neutral/N class in QueueToolbar.tsx')
  }
  return Number(match[1]) / 100
}

/** The `.queue-toolbar-strip` rules of `css`, each with its offset and declarations. */
function stripRules(css: string): Array<{ at: number; body: string }> {
  return Array.from(css.matchAll(/(?<![\w-])\.queue-toolbar-strip\s*\{([^}]*)\}/g), (m) => ({
    at: m.index ?? 0,
    body: m[1],
  }))
}

/** The brace depth at `offset`: 0 outside every block, so outside any `@layer`. */
function depthAt(css: string, offset: number): number {
  let depth = 0
  for (const ch of css.slice(0, offset)) {
    if (ch === '{') depth += 1
    if (ch === '}') depth -= 1
  }
  return depth
}

function rendererFiles(dir: string): string[] {
  const files: string[] = []
  for (const entry of readdirSync(dir)) {
    const path = join(dir, entry)
    if (statSync(path).isDirectory()) {
      files.push(...rendererFiles(path))
    } else if (/\.(tsx?|css)$/.test(entry)) {
      files.push(path)
    }
  }
  return files.sort()
}

function headerProps(): Parameters<typeof QueueHeaderRow>[0] {
  return {
    total: 3,
    selectedCount: 0,
    onToggleAll: vi.fn(),
    selectionAriaLabel: 'Select all downloads',
    statuses: ['Pending', 'Downloading', 'Done', 'Failed'],
    counts: { Pending: 2, Downloading: 1, Done: 0, Failed: 0 },
    summaryTestId: 'queue-summary',
    processorTestId: 'processor-indicator',
    processorLabel: 'Processing',
    toolbar: {
      processorState: 'Processing',
      label: 'Download queue actions',
      canStart: true,
      canPauseResume: true,
      canClearFinished: false,
      canClearAll: true,
      onStart: vi.fn(),
      onPauseResume: vi.fn(),
      onClearFinished: vi.fn(),
      onClearAll: vi.fn(),
    },
  }
}

describe('MEU-178 queue toolbar start', () => {
  it('AC-178.1 the toolbar root is relative inline-flex self-start and names TOOLBAR_START', () => {
    const source = readText(TOOLBAR_FILE)
    const roots = Array.from(source.matchAll(/<div className="([^"]*)" ref=\{containerRef\}>/g), (m) => m[1])
    expect(roots).toEqual(['relative inline-flex self-start'])
    expect(source).toMatch(/(?<![\w])TOOLBAR_START(?![\w])/)
    expect(source).not.toMatch(/(?<![\w-])ml-auto(?![\w-])/)
  })

  it('AC-178.2 the header row starts with the toolbar line, which holds the toolbar before the selection header', () => {
    render(createElement(QueueHeaderRow, headerProps()))
    const header = screen.getByTestId('queue-header-row')
    const first = header.firstElementChild as HTMLElement | null
    expect(first?.dataset.testid).toBe(LINE_ID)
    expect((testIds as Record<string, unknown>).QUEUE_TOOLBAR_LINE).toBe(LINE_ID)
    expect(first?.className).toBe('queue-toolbar-strip basis-full')
    expect(first?.contains(screen.getByTestId('queue-toolbar'))).toBe(true)
    expect(screen.getAllByTestId(LINE_ID)).toHaveLength(1)
    expect((first?.nextElementSibling as HTMLElement | null)?.dataset.testid).toBe('queue-selection-header')
  })

  it('AC-178.3 both strip tokens are declared once in each theme block as a plain six-digit hex', () => {
    const css = readText(TOKEN_FILE)
    const found = Object.fromEntries(
      Object.entries(THEME_OPENERS).map(([name, opener]) => {
        const body = blockBody(css, opener)
        const strip = declarations(body, STRIP)
        const edge = declarations(body, STRIP_EDGE)
        return [name, { strip: strip.length, edge: edge.length, hex: [...strip, ...edge].every((v) => isHex6(v)) }]
      }),
    )
    expect(found).toEqual({
      dark: { strip: 1, edge: 1, hex: true },
      light: { strip: 1, edge: 1, hex: true },
    })
  })

  it('AC-178.4 one strip rule after .emphasis-frame, the tokens named nowhere else, no raw colour in the components', () => {
    const css = readText(TOKEN_FILE)
    const rules = stripRules(css)
    expect(rules).toHaveLength(1)
    const rule = rules[0]
    const decls = Array.from(rule.body.matchAll(/([\w-]+)\s*:\s*([^;]+);/g), (m) => `${m[1]}: ${m[2].trim()}`)
    expect(decls).toEqual([
      `background: var(${STRIP})`,
      `border: 1px solid var(${STRIP_EDGE})`,
      'border-radius: var(--radius-md)',
      'padding: 0.25rem',
    ])
    const emphasis = css.indexOf('.emphasis-frame {')
    expect(emphasis).toBeGreaterThan(-1)
    expect(rule.at).toBeGreaterThan(emphasis)
    expect(depthAt(css, rule.at)).toBe(0)
    const outsideThemes = css
      .replace(blockBody(css, THEME_OPENERS.dark), '')
      .replace(blockBody(css, THEME_OPENERS.light), '')
      .replace(rule.body, '')
    expect(outsideThemes.includes(STRIP)).toBe(false)
    const elsewhere = rendererFiles(RENDERER_SRC)
      .filter((file) => file !== TOKEN_FILE && readText(file).includes(STRIP))
      .map((file) => relative(RENDERER_SRC, file).replaceAll('\\', '/'))
    expect(elsewhere).toEqual([])
    for (const file of [TOOLBAR_FILE, HEADER_FILE]) {
      const source = readText(file)
      expect(source.match(/#[0-9a-fA-F]{3,8}(?![\w])|rgba?\(|hsla?\(|oklch\(/g) ?? [], file).toEqual([])
    }
  })

  it('AC-178.5 the strip meets its floors in both themes: label and hover 4.5, edge 3.0, step 1.05', () => {
    const css = readText(TOKEN_FILE)
    const themes = {
      dark: parseThemeBlock(css, THEME_OPENERS.dark),
      light: parseThemeBlock(css, THEME_OPENERS.light),
    }
    expect(
      Object.values(themes).every((map) => isHex6(map.get(STRIP)) && isHex6(map.get(STRIP_EDGE))),
    ).toBe(true)
    const alpha = hoverAlpha()
    const short: Array<{ pair: string; ratio: number; floor: number }> = []
    for (const [name, map] of Object.entries(themes)) {
      const strip = toRgb(map, STRIP)
      const edge = toRgb(map, STRIP_EDGE)
      const page = toRgb(map, '--color-bg')
      const fg = toRgb(map, '--color-fg')
      const hover = over(toRgb(map, '--color-neutral'), alpha, strip)
      const rows: Array<[string, number, number]> = [
        [`${name} label on the strip`, ratio(fg, strip), TEXT_FLOOR],
        [`${name} label on a hovered control`, ratio(fg, hover), TEXT_FLOOR],
        [`${name} edge on the page`, ratio(edge, page), EDGE_FLOOR],
        [`${name} strip on the page`, ratio(strip, page), STEP_FLOOR],
      ]
      for (const [pair, value, floor] of rows) {
        if (value < floor) short.push({ pair, ratio: value, floor })
      }
    }
    expect(short).toEqual([])
  })

  it('guard: the ratio helper reads #767676 on white between 4.54 and 4.55', () => {
    const grey = ratio(hexRgb('#767676'), hexRgb('#ffffff'))
    expect(grey).toBeGreaterThanOrEqual(4.54)
    expect(grey).toBeLessThan(4.55)
  })
})
