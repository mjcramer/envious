// What an agent's row looks like, as properties of the drawn body, and that the
// hook hands the engine that body. Run with `claude plugin test <mod folder>`.
//
// Widths here are measured from the finished string, escape sequences stripped,
// and not with anything row.ts exports: the layout is arithmetic row.ts does on
// its own spans, so a test that reused it would agree with it by construction.
//
// Every agent, path and name below is synthetic.

import type { AgentInfo, AgentStatus, On, RenderPropsOf } from 'claude-code'
import { describe, expect, mock, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'

import {
  MAX_LEVEL,
  MIN_GAP,
  SHED,
  buildRow,
  fitRow,
  nestingDepth,
  renderRow,
} from '../hooks/row'
import type { RowAgent, RowGroups } from '../hooks/row'

const HOME = '/home/synthetic'

// The name differs from the type and every optional field is set, so each
// level of the shed order has something of this agent's to take.
const AGENT: RowAgent = {
  name: 'fixer',
  type: 'craft-engineer',
  status: 'running',
  description: 'extracting the shared width helpers from the status line scripts',
  cwd: `${HOME}/projects/acme/envious.craft-engineer`,
  model: 'claude-haiku-4-5-20251001',
  effort: 'high',
  contextWindowSize: 200_000,
  tokenCount: 63_400,
}

// Only what the type requires: no name, model, effort or context window, and
// no tokens read yet.
const BARE: RowAgent = {
  type: 'general-purpose',
  status: 'pending',
  description: '',
  cwd: '/srv/build/envious.infra-engineer',
  tokenCount: 0,
}

const GREEN = '\x1b[38;5;71m'
const BLUE = '\x1b[38;5;39m'
const RED = '\x1b[38;5;167m'
const YELLOW = '\x1b[38;5;179m'
const GREY = '\x1b[38;5;245m'
const RESET = '\x1b[0m'

const stripped = (body: string): string => body.replace(/\x1b\[[0-9;]*m/g, '')
const cells = (body: string): number => Array.from(stripped(body)).length
const words = (row: RowGroups): { left: string; right: string } => ({
  left: row.left.map(one => one.text).join(''),
  right: row.right.map(one => one.text).join(''),
})
const at = (level: number, agent: RowAgent = AGENT, columns = 200) =>
  words(buildRow(agent, level, columns, HOME))

describe('a row with room to spare', () => {
  test('shows every field, the right group ending at the last column', () => {
    const body = renderRow(AGENT, 200, HOME)
    const left =
      '● fixer:craft-engineer  ~/projects/acme/envious.craft-engineer' +
      ' · extracting the shared width helpers from the status line scripts'
    const right = 'haiku-4-5:high │ 31% · 63.4k'

    expect(fitRow(AGENT, 200, HOME).level).toBe(0)
    expect(cells(body)).toBe(200)
    expect(stripped(body)).toBe(left + ' '.repeat(200 - left.length - right.length) + right)
  })

  test('is coloured as the status line under it is', () => {
    expect(renderRow(AGENT, 200, HOME)).toBe(
      `${GREEN}●${RESET}` +
        ` \x1b[38;5;140m\x1b[1mfixer${RESET}` +
        `\x1b[2m\x1b[38;5;140m:craft-engineer${RESET}` +
        `  ${BLUE}~/projects/acme/envious.craft-engineer${RESET}` +
        `\x1b[2m${GREY} · ${RESET}` +
        `\x1b[2mextracting the shared width helpers from the status line scripts${RESET}` +
        ' '.repeat(43) +
        `\x1b[38;5;215mhaiku-4-5${RESET}` +
        `\x1b[2m\x1b[38;5;215m:high${RESET}` +
        `\x1b[2m${GREY} │ ${RESET}` +
        `${GREEN}31%${RESET}` +
        `\x1b[2m${GREY} · ${RESET}` +
        `\x1b[2m${GREY}63.4k${RESET}`,
    )
  })

  test('leaves the type out when it only repeats the name', () => {
    const named = { ...AGENT, name: 'craft-engineer' }

    expect(at(0, named).left).toMatch(/^● craft-engineer {2}~/)
  })
})

describe('the shed order, one step a level', () => {
  test('1: the directory keeps two components, the description 40 columns', () => {
    expect(at(SHED.dirToTwoComponents)).toEqual({
      left:
        '● fixer:craft-engineer  …/acme/envious.craft-engineer' +
        ' · extracting the shared width helpers fro…',
      right: 'haiku-4-5:high │ 31% · 63.4k',
    })
  })

  test('2: the description keeps 24 columns and the effort goes', () => {
    expect(at(SHED.descriptionShort)).toEqual({
      left: '● fixer:craft-engineer  …/acme/envious.craft-engineer · extracting the shared w…',
      right: 'haiku-4-5 │ 31% · 63.4k',
    })
  })

  test('3: the directory keeps its last component', () => {
    expect(at(SHED.dirToOneComponent).left).toBe(
      '● fixer:craft-engineer  …/envious.craft-engineer · extracting the shared w…',
    )
  })

  test('4: the type goes', () => {
    expect(at(SHED.type).left).toBe(
      '● fixer  …/envious.craft-engineer · extracting the shared w…',
    )
  })

  test('5: the description goes', () => {
    expect(at(SHED.description)).toEqual({
      left: '● fixer  …/envious.craft-engineer',
      right: 'haiku-4-5 │ 31% · 63.4k',
    })
  })

  test('6: the model goes', () => {
    expect(at(SHED.model).right).toBe('31% · 63.4k')
  })

  test('7: the token count goes', () => {
    expect(at(SHED.tokens).right).toBe('31%')
  })

  test('8: the context percentage goes, and with it the right group', () => {
    expect(at(SHED.contextPercent)).toEqual({
      left: '● fixer  …/envious.craft-engineer',
      right: '',
    })
  })

  test('9: the name keeps its front and the directory its tail', () => {
    const long = { ...AGENT, name: 'incident-responder' }

    // 20 columns: 4 of chrome, then 8 for the name and 8 for the directory.
    expect(at(SHED.clipIdentity, long, 20)).toEqual({
      left: '● inciden…  …ngineer',
      right: '',
    })
    // An odd column goes to the name.
    expect(at(SHED.clipIdentity, long, 21).left).toBe('● incident…  …ngineer')
    expect(MAX_LEVEL).toBe(SHED.clipIdentity)
  })

  test('a field that has gone does not come back at a narrower width', () => {
    let last = 0
    for (let columns = 240; columns >= 1; columns -= 1) {
      const { level } = fitRow(AGENT, columns, HOME)
      expect(level).toBeGreaterThanOrEqual(last)
      last = level
    }
    expect(last).toBe(MAX_LEVEL)
  })

  test('each level is used at some width, so no step sheds two things', () => {
    const used = new Set<number>()
    for (let columns = 240; columns >= 1; columns -= 1) {
      used.add(fitRow(AGENT, columns, HOME).level)
    }

    expect([...used].sort((a, b) => a - b)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
  })
})

describe('the width', () => {
  const long = { ...AGENT, name: 'incident-responder' }

  test('is never passed, from 8 columns up', () => {
    for (const agent of [AGENT, long, BARE]) {
      for (let columns = 8; columns <= 240; columns += 1) {
        expect(cells(renderRow(agent, columns, HOME))).toBeLessThanOrEqual(columns)
      }
    }
  })

  test('is filled exactly whenever there is a right group', () => {
    for (let columns = 8; columns <= 240; columns += 1) {
      const row = fitRow(AGENT, columns, HOME)
      if (row.right.length > 0) {
        const body = stripped(renderRow(AGENT, columns, HOME))
        expect(cells(body)).toBe(columns)
        expect(body).toMatch(new RegExp(` {${MIN_GAP},}\\S`))
      }
    }
  })

  test('at its narrowest still says which agent and which worktree', () => {
    expect(stripped(renderRow(long, 8, HOME))).toBe('● i…  …r')
    expect(stripped(renderRow(long, 40, HOME))).toBe('● incident-responder  …us.craft-engineer')
  })

  test('under 8 columns the row is not shrunk further: the surface cuts it', () => {
    expect(stripped(renderRow(long, 3, HOME))).toBe('● i…  …r')
  })
})

describe('the status dot', () => {
  // The body up to and including the dot: the dot's colour, then the dot.
  const dot = (status: AgentStatus): string => {
    const body = renderRow({ ...AGENT, status }, 200, HOME)

    return body.slice(0, body.indexOf('●') + 1)
  }

  test('is green while running', () => {
    expect(dot('running')).toBe(`${GREEN}●`)
  })

  test('is blue once completed', () => {
    expect(dot('completed')).toBe(`${BLUE}●`)
  })

  test('is red when failed', () => {
    expect(dot('failed')).toBe(`${RED}●`)
  })

  test('is yellow while pending or waiting', () => {
    expect(dot('pending')).toBe(`${YELLOW}●`)
    expect(dot('waiting')).toBe(`${YELLOW}●`)
  })

  test('is grey when idle, killed, or a status this build does not know', () => {
    expect(dot('idle')).toBe(`${GREY}●`)
    expect(dot('killed')).toBe(`${GREY}●`)
    expect(dot('hibernating' as AgentStatus)).toBe(`${GREY}●`)
  })
})

describe('the numbers', () => {
  const right = (tokenCount: number, contextWindowSize?: number) =>
    renderRow({ ...BARE, tokenCount, contextWindowSize }, 200, HOME)

  test('context use is green under 50%, amber under 80%, red from there', () => {
    expect(right(99_999, 200_000)).toMatch(`${GREEN}49%`)
    expect(right(100_000, 200_000)).toMatch(`${YELLOW}50%`)
    expect(right(159_999, 200_000)).toMatch(`${YELLOW}79%`)
    expect(right(160_000, 200_000)).toMatch(`${RED}80%`)
  })

  test('tokens are compact and truncated, never rounded up', () => {
    expect(stripped(right(999))).toMatch(/ 999$/)
    expect(stripped(right(1_000))).toMatch(/ 1\.0k$/)
    expect(stripped(right(1_999))).toMatch(/ 1\.9k$/)
    expect(stripped(right(1_234_567))).toMatch(/ 1\.2M$/)
  })

  test('a context window with no tokens read yet shows 0% and no count', () => {
    expect(stripped(right(0, 200_000))).toMatch(/ {3}0%$/)
  })
})

describe('fields an agent may lack', () => {
  test('a row of only what is required has a dot, the type and the directory', () => {
    const body = renderRow(BARE, 120, HOME)

    expect(stripped(body)).toBe('●:general-purpose  /srv/build/envious.infra-engineer')
    expect(body.startsWith(`${YELLOW}●`)).toBe(true)
  })

  test('a model with no context window shows the model and the tokens', () => {
    const body = renderRow({ ...BARE, model: 'claude-opus-5', tokenCount: 1_234 }, 120, HOME)

    expect(stripped(body)).toMatch(/ {3}opus-5 · 1\.2k$/)
  })

  test('an effort given as a number is shown as written', () => {
    const body = renderRow({ ...BARE, model: 'claude-opus-5', effort: 3 }, 120, HOME)

    expect(stripped(body)).toMatch(/ {3}opus-5:3$/)
  })

  test('no home directory leaves the path as it is', () => {
    expect(stripped(renderRow(AGENT, 240))).toMatch(
      '  /home/synthetic/projects/acme/envious.craft-engineer · ',
    )
  })

  test('only a home that is a whole leading component becomes ~', () => {
    const sibling = { ...BARE, cwd: '/home/synthetic-other/work' }

    expect(stripped(renderRow(sibling, 120, HOME))).toMatch('  /home/synthetic-other/work')
    expect(stripped(renderRow({ ...BARE, cwd: HOME }, 120, HOME))).toMatch(/ {2}~$/)
  })
})

describe('text the mod did not write', () => {
  test('a description with line breaks and tabs stays one line', () => {
    const body = renderRow({ ...AGENT, description: 'one\ttwo\nthree\r\nfour' }, 240, HOME)

    expect(body).not.toMatch(/[\n\r\t]/)
    expect(stripped(body)).toMatch(' · one two three  four ')
  })

  // Every field that reaches the row, each carrying `text` somewhere in it.
  // `cwd` is given no home here, so no part of it is rewritten on the way.
  const CARRIERS: Record<string, (text: string) => RowAgent> = {
    name: text => ({ ...AGENT, name: `fix${text}er` }),
    type: text => ({ ...AGENT, type: `craft${text}engineer` }),
    cwd: text => ({ ...AGENT, cwd: `/srv/build/envious${text}craft` }),
    description: text => ({ ...AGENT, description: `reading${text}the scripts` }),
    model: text => ({ ...AGENT, model: `claude-opus${text}5` }),
    // The type says a level or a number; what arrives is whatever was written.
    effort: text => ({ ...AGENT, effort: `hi${text}gh` as RowAgent['effort'] }),
  }

  // Wide enough that every field is drawn whole. The body is read as drawn,
  // escape sequences and all: stripping the mod's own colours first would
  // strip a colour the field smuggled in too, and pass.
  const drawn = (agent: RowAgent): string => renderRow(agent, 400)

  const HOSTILE: Record<string, { text: string; mustNotHold: RegExp }> = {
    'an OSC 8 link opened with ESC': {
      text: '\x1b]8;;https://example.invalid\x07',
      mustNotHold: /\x1b\]|\x07/,
    },
    // The mod's own colours are all 256-colour (38;5;n), so this one is not its.
    'a colour opened with ESC': { text: '\x1b[31m', mustNotHold: /\x1b\[31m/ },
    'a colour opened with the C1 CSI, U+009B': { text: '\u009b31m', mustNotHold: /\u009b/ },
    'a link opened with the C1 OSC, U+009D': {
      text: '\u009d8;;https://example.invalid\u009c',
      mustNotHold: /[\u009d\u009c]/,
    },
    'a right-to-left override, U+202E': { text: '\u202e', mustNotHold: /\u202e/ },
    'a bidi isolate and its end, U+2066 and U+2069': {
      text: '\u2066\u2069',
      mustNotHold: /[\u2066-\u2069]/,
    },
    'zero-width characters, U+200B to U+200F and U+FEFF': {
      text: '\u200b\u200c\u200d\u200e\u200f\ufeff',
      mustNotHold: /[\u200b-\u200f\ufeff]/,
    },
    'a line and a paragraph separator, U+2028 and U+2029': {
      text: '\u2028\u2029',
      mustNotHold: /[\u2028\u2029]/,
    },
  }

  for (const [field, carrying] of Object.entries(CARRIERS)) {
    for (const [what, { text, mustNotHold }] of Object.entries(HOSTILE)) {
      test(`${field} cannot carry ${what} into the row`, () => {
        // The fixture is only a test if the field is drawn at this width.
        expect(drawn(carrying('-'))).not.toBe(drawn(carrying('+')))

        expect(drawn(carrying(text))).not.toMatch(mustNotHold)
      })
    }
  }

  test('what is taken out leaves a space, so the width still adds up', () => {
    const body = renderRow({ ...AGENT, description: 'a\u202eb\u200bc\u009bd' }, 240, HOME)

    expect(stripped(body)).toMatch(' · a b c d ')
    expect(cells(body)).toBe(240)
  })

  test('a clip counts characters, so it never halves one', () => {
    const body = renderRow({ ...AGENT, name: '𝒂𝒃𝒄𝒅𝒆𝒇𝒈𝒉𝒊𝒋' }, 12, HOME)

    expect(stripped(body)).toBe('● 𝒂𝒃𝒄…  …eer')
  })
})

describe('how deep a row is nested', () => {
  const agents = [{ id: 'a' }, { id: 'b', parentId: 'a' }, { id: 'c', parentId: 'b' }]

  test('is 0 for an agent the main loop spawned', () => {
    expect(nestingDepth({}, agents)).toBe(0)
  })

  test('counts each ancestor', () => {
    expect(nestingDepth({ parentId: 'a' }, agents)).toBe(1)
    expect(nestingDepth({ parentId: 'c' }, agents)).toBe(3)
  })

  test('counts a parent the list no longer holds as one level', () => {
    expect(nestingDepth({ parentId: 'gone' }, agents)).toBe(1)
  })

  test('ends on parents that name each other', () => {
    const loop = [{ id: 'a', parentId: 'b' }, { id: 'b', parentId: 'a' }]

    expect(nestingDepth({ parentId: 'a' }, loop)).toBe(3)
  })
})

// ------------------------------------------------------------- the hook ---

const info = (over: Partial<AgentInfo> = {}): AgentInfo => ({
  id: 'agent-1',
  kind: 'local_agent',
  taskStatus: 'running',
  label: 'reading the status line scripts',
  startTime: 0,
  tokenSamples: [63_400],
  hasRow: true,
  ...AGENT,
  ...over,
})

const props = (over: Partial<RenderPropsOf['AgentRow']> = {}): RenderPropsOf['AgentRow'] => ({
  ...info(),
  rowIds: ['agent-1'],
  columns: 120,
  isHidden: false,
  ...over,
})

/**
 * Mounts one row through the mod and answers the props the engine was handed
 * beneath it: `body` there is what the mod drew, absent where it drew nothing.
 */
async function handedToEngine(
  $: Engine,
  on: On,
  row: RenderPropsOf['AgentRow'],
): Promise<RenderPropsOf['AgentRow']> {
  const handed: RenderPropsOf['AgentRow'][] = []
  on('ui.render', { component: 'AgentRow' }, ($, e) => {
    handed.push(e.props)
    const { Text } = $.ui.resolve(e)

    return <Text>drawn by the engine</Text>
  })

  const ui = await $.ui.mount({
    plugin: 'agent-row',
    surface: 'terminal',
    component: 'AgentRow',
    props: row,
  })
  await ui.unmount()

  expect(handed).toHaveLength(1)

  return handed[0] as RenderPropsOf['AgentRow']
}

describe('the hook', () => {
  test('draws the row at the width the surface measured', async ($, on) => {
    mock.env(on, { HOME })

    const handed = await handedToEngine($, on, props())

    expect(handed.body).toBe(renderRow(AGENT, 120, HOME))
    expect(cells(handed.body ?? '')).toBe(120)
    expect(handed.isHidden).toBe(false)
  })

  test('writes over a body the settings already drew', async ($, on) => {
    mock.env(on, { HOME })

    const handed = await handedToEngine($, on, props({ body: 'drawn by the settings' }))

    expect(handed.body).toBe(renderRow(AGENT, 120, HOME))
  })

  test('leaves the row to the engine where no width was measured', async ($, on) => {
    mock.env(on, { HOME })

    const handed = await handedToEngine($, on, props({ columns: undefined }))

    expect(handed.body).toBeUndefined()
  })

  test('draws without a home directory in the environment', async ($, on) => {
    mock.env(on, {})

    const handed = await handedToEngine($, on, props({ columns: 240 }))

    expect(handed.body).toBe(renderRow(AGENT, 240))
  })

  test('gives a nested row two columns fewer for each level', async ($, on) => {
    mock.env(on, { HOME })
    on('agent.list', () => ({
      value: [
        info({ id: 'lead' }),
        info({ id: 'middle', parentId: 'lead' }),
        info({ id: 'agent-1', parentId: 'middle' }),
      ],
    }))

    const handed = await handedToEngine($, on, props({ parentId: 'middle' }))

    expect(handed.body).toBe(renderRow(AGENT, 116, HOME))
    expect(cells(handed.body ?? '')).toBe(116)
  })
})
