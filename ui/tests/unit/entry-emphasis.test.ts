/** @vitest-environment jsdom */

/**
 * MEU-171 — entry sections carry a token-driven emphasis frame (AC-171.1 … AC-171.5).
 *
 * Every colour is read from `TOKEN_FILE` at test time, so this file names no candidate value
 * and a token edit moves the ratios with nothing to re-pin. The block parser, the luminance,
 * the ratio and the source-over tint are copied from `light-accent-contrast.test.ts`.
 *
 * `EMPHASIS_TOKENS`: `--color-emphasis` and `--color-emphasis-edge`, once in each theme block.
 * `EMPHASIS_FLOORS`: text 4.5:1 on the surface and on the accent's 12 % and 20 % tints over
 * it; the edge 3.0:1 against the page and the surface 1.05:1 against the page (WCAG 2.2
 * ratio, 0.04045 threshold, unrounded).
 * `EMPHASIS_FRAME`: one `.emphasis-frame` rule after `.outline-btn:hover`, the only place
 * outside the theme blocks that names the tokens.
 * `EMPHASIS_WHERE`: the help card and the two entry rows carry the class.
 */

import { readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { describe, expect, it } from 'vitest'

import { DOWNLOADER_TEST_IDS } from '../../src/renderer/src/features/downloader/DownloaderPage'
import { TRANSCRIPT_TEST_IDS } from '../../src/renderer/src/features/transcript/TranscriptPage'

const here = dirname(fileURLToPath(import.meta.url))
const repoRoot = resolve(here, '../../..')
const RENDERER = resolve(repoRoot, 'ui/src/renderer/src')
const TOKEN_FILE = resolve(RENDERER, 'styles.css')
const HELP_CARD = resolve(RENDERER, 'components/help/HelpCard.tsx')
const DOWNLOADER = resolve(RENDERER, 'features/downloader/DownloaderPage.tsx')
const TRANSCRIPT = resolve(RENDERER, 'features/transcript/TranscriptPage.tsx')
const E2E_IDS = resolve(repoRoot, 'ui/tests/e2e/test-ids.ts')

const DARK_OPEN = '@theme {'
const LIGHT_OPEN = ':root:not(.dark) {'
const SURFACE = '--color-emphasis'
const EDGE = '--color-emphasis-edge'
const TEXT_FLOOR = 4.5
const EDGE_FLOOR = 3.0
const STEP_FLOOR = 1.05
const TINTS = [0.12, 0.2]

/** Matches a token name and not a longer name that starts with it. */
const SURFACE_NAME = /--color-emphasis(?![\w-])/g
const EDGE_NAME = /--color-emphasis-edge(?![\w-])/g

type Rgb = [number, number, number]

const read = (path: string): string => readFileSync(path, 'utf-8')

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

/** Every value a block declares for one token, so a token written twice is seen. */
function declarations(css: string, opener: string, token: string): string[] {
  const out: string[] = []
  for (const match of blockBody(css, opener).matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) {
    if (match[1] === token) {
      out.push(match[2].trim())
    }
  }
  return out
}

function themes(): { dark: Map<string, string>; light: Map<string, string> } {
  const css = read(TOKEN_FILE)
  return {
    dark: parseThemeBlock(css, DARK_OPEN),
    light: parseThemeBlock(css, LIGHT_OPEN),
  }
}

function hexRgb(value: string): Rgb {
  const match = /^#([0-9a-fA-F]{6})$/.exec(value)
  if (match === null) {
    throw new Error(`not a plain 6-digit hex: ${value}`)
  }
  const int = Number.parseInt(match[1], 16)
  return [(int >> 16) & 0xff, (int >> 8) & 0xff, int & 0xff]
}

function toRgb(map: Map<string, string>, token: string): Rgb {
  const value = map.get(token)
  if (value === undefined) {
    throw new Error(`token ${token} is not defined in this theme block`)
  }
  return hexRgb(value)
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

/** Each pair below its floor, with its ratio, so a failure names every short pair. */
function shortPairs(theme: string, map: Map<string, string>): string[] {
  const surface = toRgb(map, SURFACE)
  const accent = toRgb(map, '--color-accent')
  const pairs: [string, Rgb, Rgb, number][] = [
    ['fg on surface', toRgb(map, '--color-fg'), surface, TEXT_FLOOR],
    ['fg-muted on surface', toRgb(map, '--color-fg-muted'), surface, TEXT_FLOOR],
    ['accent on surface', accent, surface, TEXT_FLOOR],
    ...TINTS.map(
      (alpha): [string, Rgb, Rgb, number] => [
        `accent on its ${Math.round(alpha * 100)} % tint`,
        accent,
        over(accent, alpha, surface),
        TEXT_FLOOR,
      ],
    ),
  ]
  return pairs
    .map(([label, a, b, floor]) => [label, ratio(a, b), floor] as const)
    .filter(([, value, floor]) => value < floor)
    .map(([label, value, floor]) => `${theme}: ${label} ${value.toFixed(3)} < ${floor}`)
}

function rendererFiles(dir: string): string[] {
  const out: string[] = []
  for (const name of readdirSync(dir)) {
    const path = join(dir, name)
    if (statSync(path).isDirectory()) {
      out.push(...rendererFiles(path))
    } else {
      out.push(path)
    }
  }
  return out
}

function count(text: string, pattern: RegExp): number {
  return [...text.matchAll(pattern)].length
}

const FRAME_RULE = /\.emphasis-frame\s*\{([^}]*)\}/g
const FRAME_DECLARATIONS = [
  'border: 1px solid var(--color-emphasis-edge)',
  'border-radius: var(--radius-md)',
  'background: var(--color-emphasis)',
  'padding: 0.75rem',
]

describe('MEU-171 entry emphasis', () => {
  it('guard contrast helper: #767676 on #ffffff is 4.54', () => {
    const value = ratio(hexRgb('#767676'), hexRgb('#ffffff'))
    expect(value).toBeGreaterThanOrEqual(4.54)
    expect(value).toBeLessThan(4.55)
  })

  it('guard contrast helper: #777777 on #ffffff is below 4.5', () => {
    expect(ratio(hexRgb('#777777'), hexRgb('#ffffff'))).toBeLessThan(TEXT_FLOOR)
  })

  it('AC-171.1 both emphasis tokens are declared once in each theme block as a plain hex', () => {
    const css = read(TOKEN_FILE)
    for (const opener of [DARK_OPEN, LIGHT_OPEN]) {
      for (const token of [SURFACE, EDGE]) {
        const values = declarations(css, opener, token)
        expect(values, `${opener} ${token}`).toHaveLength(1)
        expect(values[0], `${opener} ${token}`).toMatch(/^#[0-9a-fA-F]{6}$/)
      }
    }
  })

  it('AC-171.2 text on the emphasis surface and its accent tints meets 4.5:1 in both themes', () => {
    const { dark, light } = themes()
    expect(dark.has(SURFACE), `dark ${SURFACE}`).toBe(true)
    expect(light.has(SURFACE), `light ${SURFACE}`).toBe(true)
    expect([...shortPairs('dark', dark), ...shortPairs('light', light)]).toEqual([])
  })

  it('AC-171.3 the edge and the surface step stand apart from the page by luminance', () => {
    const { dark, light } = themes()
    for (const [theme, map] of [
      ['dark', dark],
      ['light', light],
    ] as const) {
      expect(map.has(EDGE), `${theme} ${EDGE}`).toBe(true)
      expect(map.has(SURFACE), `${theme} ${SURFACE}`).toBe(true)
      const page = toRgb(map, '--color-bg')
      expect(ratio(toRgb(map, EDGE), page), `${theme} edge vs page`).toBeGreaterThanOrEqual(
        EDGE_FLOOR,
      )
      expect(ratio(toRgb(map, SURFACE), page), `${theme} surface vs page`).toBeGreaterThanOrEqual(
        STEP_FLOOR,
      )
    }
  })

  it('AC-171.4 one emphasis-frame rule holds the tokens and no component holds a raw colour', () => {
    const css = read(TOKEN_FILE)
    const rules = [...css.matchAll(FRAME_RULE)]
    expect(rules).toHaveLength(1)
    const body = rules[0][1]
    const found = body
      .split(';')
      .map((part) => part.trim().replace(/\s+/g, ' '))
      .filter((part) => part !== '')
    expect(found).toEqual(FRAME_DECLARATIONS)
    const hover = css.indexOf('.outline-btn:hover')
    expect(hover).toBeGreaterThan(-1)
    expect(rules[0].index ?? -1).toBeGreaterThan(hover)

    // styles.css names each token once per theme block and once in the rule; no other file does.
    expect(count(css, SURFACE_NAME)).toBe(3)
    expect(count(css, EDGE_NAME)).toBe(3)
    const others = rendererFiles(RENDERER)
      .filter((path) => resolve(path) !== TOKEN_FILE)
      .filter((path) => read(path).includes('--color-emphasis'))
    expect(others).toEqual([])

    for (const path of [HELP_CARD, DOWNLOADER, TRANSCRIPT]) {
      const raw = read(path).match(/#[0-9a-fA-F]{3,8}\b|\brgb\(|\bhsl\(|\boklch\(/g) ?? []
      expect(raw, path).toEqual([])
    }
  })

  it('AC-171.5 the help card and the two entry rows carry the emphasis frame', () => {
    const help = read(HELP_CARD)
    const downloader = read(DOWNLOADER)
    const transcript = read(TRANSCRIPT)
    expect(help).toMatch(/data-testid="help-card"\s+className="emphasis-frame mb-4"/)
    expect(downloader).toMatch(
      /data-testid="download-url-section"\s+className="emphasis-frame flex flex-wrap items-end gap-2"/,
    )
    expect(transcript).toMatch(
      /data-testid="transcript-channel-section"\s+className="emphasis-frame flex flex-wrap items-center gap-2"/,
    )
    expect(count(help, /emphasis-frame/g)).toBe(1)
    expect(count(transcript, /emphasis-frame/g)).toBe(1)
    expect(DOWNLOADER_TEST_IDS as readonly string[]).toContain('download-url-section')
    expect(TRANSCRIPT_TEST_IDS as readonly string[]).toContain('transcript-channel-section')
    const e2eIds = read(E2E_IDS)
    expect(e2eIds).toContain("'download-url-section'")
    expect(e2eIds).toContain("'transcript-channel-section'")
  })
})
