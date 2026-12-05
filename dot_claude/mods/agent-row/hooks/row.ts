// The body of one agent's row in the agent list: pure functions from an agent
// and a width to a string, with nothing of the engine in them so they can be
// tested, and read, without one. register.ts is the only caller.
//
// The idea is the one statusline-lib.sh is built on, for the same reason. A row
// is a left group and a right group built at a "level": level 0 is everything,
// and each step up drops or shortens the least informative thing still there.
// fitRow raises the level until the row fits, so a narrow panel loses fields in
// an order chosen here instead of having its tail cut by whatever draws it.

import type { AgentInfo } from 'claude-code'

/** The fields of an agent a row is drawn from. */
export type RowAgent = Pick<
  AgentInfo,
  | 'name'
  | 'type'
  | 'status'
  | 'description'
  | 'cwd'
  | 'model'
  | 'effort'
  | 'contextWindowSize'
  | 'tokenCount'
>

// ---------------------------------------------------------------- palette ---
// The same 256-colour codes as statusline-lib.sh, so the rows match the status
// line drawn under them. A change to one palette belongs in the other.
const RESET = '\x1b[0m'
const BOLD = '\x1b[1m'
const DIM = '\x1b[2m'
const BLUE = '\x1b[38;5;39m'
const PURPLE = '\x1b[38;5;140m'
const GOLD = '\x1b[38;5;215m'
const GREEN = '\x1b[38;5;71m'
const YELLOW = '\x1b[38;5;179m'
const RED = '\x1b[38;5;167m'
const GREY = '\x1b[38;5;245m'

/**
 * A run of text in one style. A row is built as spans, never as a finished
 * string, so its width is read off the text and no escape sequence ever has to
 * be parsed back out to measure it.
 */
type Span = { readonly style: string; readonly text: string }

const styled = (style: string, text: string): Span => ({ style, text })
const plain = (text: string): Span => ({ style: '', text })

const SEPARATOR = styled(DIM + GREY, ' │ ')
const DOT = styled(DIM + GREY, ' · ')

/** The two groups of a row: one flush left, the other flush right. */
export type RowGroups = { readonly left: readonly Span[]; readonly right: readonly Span[] }

// ------------------------------------------------------------- text width ---

// Characters, not UTF-16 units, so a clip never splits a surrogate pair. Every
// character is counted as one cell: right for all this module adds, and for the
// names, paths and model ids it is handed. A description holding wide glyphs
// (CJK, emoji) is under-counted by one cell a glyph, and the surface then cuts
// that row at its edge; the bash this replaces measured the same way.
const chars = (text: string): string[] => Array.from(text)

const width = (spans: readonly Span[]): number =>
  spans.reduce((total, one) => total + chars(one.text).length, 0)

const paint = (spans: readonly Span[]): string =>
  spans.map(one => (one.style === '' ? one.text : one.style + one.text + RESET)).join('')

// What a field may not carry into a row, each replaced by a space:
//   Cc      C0 and C1 controls: a line break makes the row taller, and ESC,
//           CSI (U+009B) or OSC (U+009D) opens an escape sequence the surface
//           would draw as a colour or a link of the text's choosing
//   Cf      format characters: the bidi embeddings, overrides and isolates
//           reorder what is shown, and the zero-width ones hide text
//   Zl, Zp  the line and paragraph separators, line breaks by another name
// A space and not nothing, so the width arithmetic still counts one cell for
// one character and two words a control stood between do not run together.
// Cf includes the zero-width joiner, so a joined emoji in a description comes
// apart into its pieces; that is the price of not letting the others through.
const UNPRINTABLE = /[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/gu

/**
 * A field as one line of printable text. Every field here is text the mod did
 * not write: an agent's name and task are a model's words, and its directory
 * and model id are only as trustworthy as whatever set them.
 */
function oneLine(text: string): string {
  return text.replace(UNPRINTABLE, ' ')
}

/** Clip keeping the front, marking the cut. For names: the front identifies them. */
function clipTail(text: string, max: number): string {
  const all = chars(text)
  const room = Math.max(max, 1)

  return all.length > room ? `${all.slice(0, room - 1).join('')}…` : text
}

/**
 * Clip keeping the end, marking the cut. For directories: the tail is the part
 * that names the worktree (envious.craft-engineer), so it is what is kept.
 */
function clipHead(text: string, max: number): string {
  const all = chars(text)
  const room = Math.max(max, 1)

  return all.length > room ? `…${all.slice(all.length - room + 1).join('')}` : text
}

/** Keep only the last `keep` components of a path: drop the lead, never the tail. */
function elidePath(path: string, keep: number): string {
  const parts = path.split('/')

  return parts.length > keep ? `…/${parts.slice(-keep).join('/')}` : path
}

/** Shorten a path against the home directory, the way a shell prompt does. */
function tildePath(path: string, home: string | undefined): string {
  if (home === undefined || home === '' || home === '/') {
    return path
  }
  if (path === home) {
    return '~'
  }

  return path.startsWith(`${home}/`) ? `~${path.slice(home.length)}` : path
}

/**
 * Model ids arrive resolved ("claude-opus-5", "claude-haiku-4-5-20251001"). The
 * vendor prefix and the date stamp are the same on every row, so they are pure
 * overhead in a column that has to compete with the agent's name.
 */
function shortModel(model: string): string {
  return model.replace(/^claude-/, '').replace(/-2\d{7}$/, '')
}

// --------------------------------------------------------------- numbers ---

/** A count as a whole number; anything that is not one (absent, NaN) is 0. */
function count(value: number | undefined): number {
  return value !== undefined && Number.isFinite(value) ? Math.round(value) : 0
}

/** Compact token counts, truncated not rounded: 1234 -> 1.2k, 1234567 -> 1.2M. */
function formatTokens(tokens: number): string {
  if (tokens >= 1_000_000) {
    return `${Math.trunc(tokens / 1_000_000)}.${Math.trunc((tokens % 1_000_000) / 100_000)}M`
  }
  if (tokens >= 1_000) {
    return `${Math.trunc(tokens / 1_000)}.${Math.trunc((tokens % 1_000) / 100)}k`
  }

  return String(tokens)
}

/** Colour by utilisation: green under 50%, amber under 80%, red above. */
function percentStyle(percent: number): string {
  if (percent >= 80) {
    return RED
  }

  return percent >= 50 ? YELLOW : GREEN
}

/**
 * The colour of the leading dot. The dot is always drawn and only its colour is
 * a claim, so a status this build does not know (a later engine's) stays grey
 * instead of being guessed at. `idle` and `killed` are grey on purpose: neither
 * is working, waiting on anyone, finished or failed.
 */
function statusStyle(status: string): string {
  switch (status) {
    case 'running':
      return GREEN
    case 'completed':
      return BLUE
    case 'failed':
      return RED
    case 'pending':
    case 'waiting':
      return YELLOW
    default:
      return GREY
  }
}

// ----------------------------------------------------------------- layout ---

/**
 * The level from which each thing is gone, one step a level. A row built at
 * level n has taken every step up to and including n.
 *
 * Eliding the directory comes before dropping the description because elision
 * keeps everything that identifies the worktree (the tail) while dropping the
 * description loses it outright. The name and the directory's tail go last:
 * they are the two fields that say which agent and which worktree a row is.
 */
export const SHED = {
  /** Directory to its last two components, description to 40 columns. */
  dirToTwoComponents: 1,
  /** Description to 24 columns, and the effort suffix goes. */
  descriptionShort: 2,
  /** Directory to its last component. */
  dirToOneComponent: 3,
  /** The agent type, shown only when it differs from the name. */
  type: 4,
  description: 5,
  model: 6,
  tokens: 7,
  contextPercent: 8,
  /** The name and the directory clipped against a budget. */
  clipIdentity: 9,
} as const

/** The last level: what is left when nothing else can go. */
export const MAX_LEVEL = SHED.clipIdentity

/** Smallest gap that still reads as two separate groups. */
export const MIN_GAP = 3

// What a row costs besides the name and the directory once everything else is
// shed: the dot, the space after it, and the two spaces before the directory.
const IDENTITY_CHROME = 4

// The least the name and the directory share at the last level. Below
// IDENTITY_CHROME + this many columns a row is wider than its room, and the
// surface cuts it at the row's edge: two characters each is the least that
// still tells one row from the next.
const MIN_IDENTITY_BUDGET = 4

/** The row's two groups at one level, for a row `columns` wide. */
export function buildRow(
  agent: RowAgent,
  level: number,
  columns: number,
  home?: string,
): RowGroups {
  const fullName = oneLine(agent.name ?? '')
  const type = oneLine(agent.type)

  let dir = tildePath(oneLine(agent.cwd), home)
  if (level >= SHED.dirToOneComponent) {
    dir = elidePath(dir, 1)
  } else if (level >= SHED.dirToTwoComponents) {
    dir = elidePath(dir, 2)
  }

  let description = oneLine(agent.description)
  if (level >= SHED.description) {
    description = ''
  } else if (level >= SHED.descriptionShort) {
    description = clipTail(description, 24)
  } else if (level >= SHED.dirToTwoComponents) {
    description = clipTail(description, 40)
  }

  let name = fullName
  if (level >= SHED.clipIdentity) {
    const budget = Math.max(columns - IDENTITY_CHROME, MIN_IDENTITY_BUDGET)
    const share = Math.ceil(budget / 2)
    name = clipTail(name, share)
    dir = clipHead(dir, budget - share)
  }

  const left: Span[] = [styled(statusStyle(agent.status), '●')]
  if (name !== '') {
    left.push(plain(' '), styled(PURPLE + BOLD, name))
  }
  // The type only earns its columns when it says something the name does not.
  if (level < SHED.type && type !== '' && type !== fullName) {
    left.push(styled(DIM + PURPLE, `:${type}`))
  }
  if (dir !== '') {
    left.push(plain('  '), styled(BLUE, dir))
  }
  if (description !== '') {
    left.push(DOT, styled(DIM, description))
  }

  const right: Span[] = []
  const model = oneLine(agent.model ?? '')
  if (level < SHED.model && model !== '') {
    right.push(styled(GOLD, shortModel(model)))
    const effort = agent.effort === undefined ? '' : oneLine(String(agent.effort))
    if (level < SHED.descriptionShort && effort !== '') {
      right.push(styled(DIM + GOLD, `:${effort}`))
    }
  }

  const tokens = count(agent.tokenCount)
  const contextWindow = count(agent.contextWindowSize)
  if (level < SHED.contextPercent && contextWindow > 0) {
    const percent = Math.trunc((tokens * 100) / contextWindow)
    if (right.length > 0) {
      right.push(SEPARATOR)
    }
    right.push(styled(percentStyle(percent), `${percent}%`))
  }
  if (level < SHED.tokens && tokens > 0) {
    if (right.length > 0) {
      right.push(DOT)
    }
    right.push(styled(DIM + GREY, formatTokens(tokens)))
  }

  return { left, right }
}

/** The columns a row's groups need: both, and the least gap between them. */
function needed(row: RowGroups): number {
  const right = width(row.right)

  return width(row.left) + (right > 0 ? MIN_GAP + right : 0)
}

/**
 * The richest row that fits `columns`, and the level it was built at.
 *
 * The steps are deliberately fine: dropping two things in one step costs a
 * field that would have fitted on its own. The last level is returned whether
 * or not it fits, since there is nothing left to shed.
 */
export function fitRow(
  agent: RowAgent,
  columns: number,
  home?: string,
): RowGroups & { readonly level: number } {
  for (let level = 0; level < MAX_LEVEL; level += 1) {
    const row = buildRow(agent, level, columns, home)
    if (needed(row) <= columns) {
      return { ...row, level }
    }
  }

  return { ...buildRow(agent, MAX_LEVEL, columns, home), level: MAX_LEVEL }
}

/**
 * The row body for an agent in a row `columns` wide: the left group flush left
 * and the right group ending exactly at `columns`, so every row drawn at one
 * width ends its right group in the same column.
 *
 * @param columns the cells the row's body has, as the surface measured them
 * @param home the home directory, shown as `~` at the front of the directory
 */
export function renderRow(agent: RowAgent, columns: number, home?: string): string {
  const { left, right } = fitRow(agent, columns, home)
  if (right.length === 0) {
    return paint(left)
  }
  const gap = Math.max(columns - width(left) - width(right), MIN_GAP)

  return paint(left) + ' '.repeat(gap) + paint(right)
}

/**
 * How many agents deep a row is nested: 0 for one the main loop spawned.
 *
 * An ancestor the list no longer holds still counts as one level, since
 * `parentId` alone says the row is nested. Counting a level too many only
 * sheds a field two columns early; a level too few overflows the row.
 *
 * @param agents every agent of the session, as `$.agent.list()` gives them
 */
export function nestingDepth(
  agent: Pick<AgentInfo, 'parentId'>,
  agents: readonly Pick<AgentInfo, 'id' | 'parentId'>[],
): number {
  const parentOf = new Map(agents.map(one => [one.id, one.parentId]))
  let depth = 0
  let parent = agent.parentId
  // Bounded by the list's size, so parents that name each other cannot spin.
  while (parent !== undefined && depth <= agents.length) {
    depth += 1
    parent = parentOf.get(parent)
  }

  return depth
}
