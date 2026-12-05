// Draws each agent's row in the agent list under the prompt: status dot, name,
// type, worktree directory and task on the left; model, context use and tokens
// on the right. This is the wiring only; row.ts holds what a row looks like.
//
// It replaces the `subagentStatusLine` command the settings used to name, and
// does not need it gone: a `body` that setting already drew is written over.
//
// Degradation: whenever this cannot draw a row properly, the engine's own row
// shows. A row whose width the surface has not measured is passed on as it
// came, and a hook that throws is skipped by the engine, which goes on to its
// own row and says why in the debug log (`claude --debug`). So nothing is
// caught here: a catch would only hide that line.

import type { Register } from 'claude-code'

import { nestingDepth, renderRow } from './row'

// What each level of nesting takes out of `columns` for the row's connector
// (AgentRow's `columns`, in the engine's types).
const CONNECTOR_COLUMNS = 2

export const register: Register = on => {
  on('ui.render', { component: 'AgentRow' }, async ($, e, next) => {
    const { columns, parentId } = e.props
    // Nothing to fit the row against. Guessing a width is what clips the end
    // of a row, and the end is where the fields that identify it are.
    if (columns === undefined || columns <= 0) {
      return next(e)
    }

    // `columns` is a top-level row's. Only a nested row pays for the list.
    const depth = parentId === undefined ? 0 : nestingDepth(e.props, await $.agent.list())
    const home = await $.env.get('HOME')
    const body = renderRow(e.props, columns - CONNECTOR_COLUMNS * depth, home)

    return next({ ...e, props: { ...e.props, body } })
  })
}
