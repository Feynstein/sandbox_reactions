/* switch.mjs - the switch: a Claude Code plugin that sets every request's model and level from the
 * block's heading (PLAYBOOK annex §A.10).
 *
 *   node tools/pb/switch.mjs build [--out <dir>] [--json]        the plugin folder (default: outside every checkout), ready to install
 *   node tools/pb/switch.mjs explain --prompt <text> [--opened <file>] [--root <dir>] [--json]
 *   node tools/pb/switch.mjs selftest [--json]
 *
 * Two lives, one file. Installed (`build`, then the client's `plugin marketplace add` and `plugin
 * install`, once per box, user scope), it is the plugin's hooks module: Claude Code loads it in an
 * environment of its own - no Node, no import of any kind, every read through `$` - and on each model
 * request of the main loop (a `turn.step` without `agentId`) it
 *   1. finds the block: the session's first typed prompt, tags stripped - `execute <id>` (§14.5) or
 *      `do task <id>`, a whole id or the plan's local one, in any case; the plan is the one .md path
 *      that prompt names, else the file the IDE had open (`<ide_opened_file>`), else plan.py's default
 *      (the newest milestones/<m>/<m>_implementation_plan.md holding a TODO or IN PROGRESS block);
 *      no id, two ids, no plan -> none;
 *   2. reads that plan's heading for the id - outside code fences, exactly one: the segment after the
 *      type tag is the rating, and `switch` must be the segment after it (§3.2);
 *   3. maps the rating through RUNGS to a model id and a level and sends the request on with them.
 * Nothing found, no switch segment, a rating RUNGS lacks, a sub-agent's request, any read that fails ->
 * the request goes on untouched: the lead's pick. The answer is kept per session id: a later prompt
 * never moves it, a new session (`/clear` makes one) reads again. A switched session re-reads its one
 * heading on every request: ` · switch` gone, the heading gone or the plan unreadable -> the decision
 * is dropped for the session and every request after goes untouched; a miss is never re-read, so a
 * segment added mid-session, or a new rating, waits for the next session.
 * Run by Node (>= 20.16, for process.getBuiltinModule), it is a tool in the §4 Rule 4 shape: one
 * counts line, failures only when non-zero, `=== GO ===` / `=== NO-GO: <reason> ===`, exit 0 / 1.
 * Nothing here writes outside `build`'s folder and the selftest's own temp folder.
 */

const VERSION = '12.3.13'
const PLUGIN = 'pb-switch'
const MARKET = 'pb'

// The ladder's rungs, in the heading's words -> [model id, level] (the ids the rung skills named).
// A rung the ladder adds is added here; a rating not listed passes untouched.
const RUNGS = {
  'Fable 5.2, xhigh': ['claude-fable-5-2', 'xhigh'],
  'Fable 5.2, high': ['claude-fable-5-2', 'high'],     // the gate rung of this repository's ladder (a project's own local 12.3.11 held it first)
  'Fable 5.1, high': ['claude-fable-5-1', 'high'],
  'Opus 5.5, max': ['claude-opus-5-5', 'max'],
  'Opus 5.5, xhigh': ['claude-opus-5-5', 'xhigh'],
  'Opus 5.5, high': ['claude-opus-5-5', 'high'],
  'Sonnet 5.5, high': ['claude-sonnet-5-5', 'high'],
  'Sonnet 5.5, medium': ['claude-sonnet-5-5', 'medium'],
  'Haiku 5.5, high': ['claude-haiku-5-5', 'high'],
}
const TRANSCRIPT_CAP = 4096          // messages() returns the newest 4096: at the cap the first prompt may be cut

// ------------------------------------------------------------------ the pure steps (the selftest's seams)
const F = {
  // The first user message with text once its tags are stripped; the IDE's opened file up to it.
  launchOf(messages) {
    let opened = null
    for (const m of messages || []) {
      if (!m || m.role !== 'user') continue
      const raw = String(m.text || '')
      const o = /<ide_opened_file>[^<]*?opened the file (.+?) in the IDE/.exec(raw)
      if (o && !opened) opened = o[1].trim()
      const prompt = stripTags(raw).trim()
      if (prompt) return { prompt, opened, raw }
    }
    return null
  },
  // Every id the prompt names after `task` or `execute`, in any case (`t37d` is `T37d`); the caller wants
  // exactly one. A lowercase word with no digit is prose (`the task agent`), never an id.
  idsOf(prompt) {
    const ids = new Map()
    for (const m of prompt.matchAll(/\b(?:[Tt]ask|[Ee]xecute)\s+([A-Za-z0-9][\w.-]*)/g)) {
      const id = m[1].replace(/[.-]+$/, '')
      if (!/^[A-Z0-9]/.test(id) && !/\d/.test(id)) continue
      if (!ids.has(id.toLowerCase())) ids.set(id.toLowerCase(), id)
    }
    return [...ids.values()]
  },
  // The plan: the one .md path the prompt names (one implementation plan among several), else the opened file.
  planOf(launch) {
    const mds = [...new Set(launch.prompt.match(/[^\s'"`«»()<>]+\.md\b/g) || [])]
    if (mds.length === 1) return mds[0]
    if (mds.length > 1) {
      const plans = mds.filter(p => /implementation_plan\.md$/.test(p))
      return plans.length === 1 ? plans[0] : null
    }
    return launch.opened && /\.md$/.test(launch.opened) ? launch.opened : null
  },
  // plan.py's default plan, for a launch that names none and has no .md open: the newest
  // milestones/*/*implementation_plan.md (by mtime) holding a TODO or IN PROGRESS block, else the newest.
  async defaultPlan(root, list, read) {
    const cands = []
    for (const d of await list(joinPath(root, 'milestones'))) {
      if (d.kind !== 'dir') continue
      let files = []
      try { files = await list(joinPath(root, `milestones/${d.name}`)) } catch (e) { continue }
      for (const f of files) if (f.kind === 'file' && /implementation_plan\.md$/.test(f.name)) cands.push({ path: `milestones/${d.name}/${f.name}`, mtime: f.mtimeMs })
    }
    cands.sort((a, b) => b.mtime - a.mtime)
    for (const c of cands) {
      let text
      try { text = String(await read(joinPath(root, c.path))) } catch (e) { continue }
      if (/^- Status: *(TODO|IN PROGRESS)\b/m.test(text)) return c.path
    }
    return cands.length ? cands[0].path : null
  },
  // The one heading of that id outside code fences, the case ignored; a local id matches the part after the milestone prefix.
  headingFor(text, id) {
    const whole = /^\d*M[\d.]+[a-z]?-/i.test(id), want = id.toLowerCase()
    const hits = []
    let fence = null
    for (const line of text.split(/\r?\n/)) {
      const f = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line)
      if (f) {
        if (!fence) fence = f[1]
        else if (f[1][0] === fence[0] && f[1].length >= fence.length && !f[2].trim()) fence = null
        continue
      }
      if (fence) continue
      const h = /^## (\d*M[\d.]+[a-z]?)-(\S+) · /.exec(line)
      if (h && (whole ? `${h[1]}-${h[2]}`.toLowerCase() === want : h[2].toLowerCase() === want)) hits.push(line)
    }
    return hits.length === 1 ? hits[0] : null
  },
  // The rating after the type tag, only when ` · switch` follows it. The tag is the first segment after
  // the id and the title that is wholly bold, whatever it holds (`**BUILD + LEAD go**`, §3.2); a bold
  // word inside the title is no tag.
  rungOf(heading) {
    const seg = heading.split(' · ').map(s => s.trim())
    const t = seg.findIndex((s, i) => i > 1 && /^\*\*[^*]+\*\*$/.test(s))
    return t > 0 && seg[t + 2] === 'switch' && seg[t + 1] ? seg[t + 1] : null
  },
  // `build`'s default folder: the client's own, never a checkout's (`.claude/` is tracked in some projects).
  defaultOut(env, home, join) {
    return join(env.CLAUDE_CONFIG_DIR || join(home, '.claude'), PLUGIN + '-src')
  },
  mapRung(rating) {
    return Object.prototype.hasOwnProperty.call(RUNGS, rating) ? { model: RUNGS[rating][0], effort: RUNGS[rating][1] } : null
  },
  // A kept decision on a later request: a switch holds only while its one heading still carries
  // ` · switch` (the launch rung kept); anything else drops it. A miss stays a miss, unread.
  async again(d, read) {
    if (!d || !d.model) return d
    let text = null
    try { text = String(await read(d.plan)) } catch (e) { text = null }
    const heading = text === null ? null : F.headingFor(text, d.id)
    if (heading && F.rungOf(heading)) return d
    return { why: text === null ? `the plan no longer reads: ${d.plan}` : heading ? '`· switch` removed from its heading mid-session'
      : `no single heading for ${d.id} in ${d.plan} any more`, id: d.id, plan: d.plan, dropped: true }
  },
}

function stripTags(s) {
  return s.replace(/<([a-z][\w-]*)\b[^>]*>[\s\S]*?<\/\1>/g, ' ')
}

function joinPath(root, p) {
  if (/^([\\/]|[A-Za-z]:[\\/]|~)/.test(p)) return p
  return String(root || '').replace(/[\\/]+$/, '') + '/' + p.replace(/^\.[\\/]/, '')
}

// launch -> { id, plan, heading, rating, model, effort } or { why } (untouched). `read` may reject.
async function decide(launch, root, read, list) {
  if (!launch) return { why: 'no typed prompt' }
  const ids = F.idsOf(launch.prompt)
  if (ids.length !== 1) return { why: ids.length ? `the prompt names ${ids.length} ids: ${ids.join(', ')}` : 'the prompt names no block' }
  let plan = F.planOf(launch)
  if (!plan) {
    try { plan = await F.defaultPlan(root, list, read) } catch (e) { plan = null }
    if (!plan) return { why: 'no plan: the prompt names none, the IDE had no .md open and no milestones/*/*implementation_plan.md reads', id: ids[0] }
  }
  const path = joinPath(root, plan)
  let text
  try { text = await read(path) } catch (e) { return { why: `the plan does not read: ${path}`, id: ids[0] } }
  const heading = F.headingFor(String(text), ids[0])
  if (!heading) return { why: `no single heading for ${ids[0]} in ${path}`, id: ids[0], plan: path }
  const rating = F.rungOf(heading)
  if (!rating) return { why: 'no rating followed by `· switch` in its heading', id: ids[0], plan: path, heading }
  const to = F.mapRung(rating)
  if (!to) return { why: `the rating "${rating}" is not a rung of RUNGS`, id: ids[0], plan: path, heading, rating }
  return { id: ids[0], plan: path, heading, rating, model: to.model, effort: to.effort }
}

// ------------------------------------------------------------------ the plugin
const CACHE = new Map()

async function decision($) {
  const sid = await $.session.id()
  if (CACHE.has(sid)) {
    const kept = CACHE.get(sid), d = await F.again(kept, p => $.fs.read(p))
    if (d !== kept) CACHE.set(sid, d)
    return d
  }
  const messages = await $.session.messages()
  if (messages.length >= TRANSCRIPT_CAP) return { why: 'the transcript is past the cap: its first prompt may be cut' }
  const launch = F.launchOf(messages)
  if (!launch) return { why: 'no typed prompt yet' }                 // not kept: the next request looks again
  const d = await decide(launch, await $.session.root(), p => $.fs.read(p), p => $.fs.list(p))
  CACHE.set(sid, d)
  return d
}

export const register = (on) => {
  on('turn.step', async function* ($, e, next) {
    if (e.agentId !== undefined && e.agentId !== null) return yield* next(e)
    let d = null
    try { d = await decision($) } catch (err) { d = null }
    if (!d || !d.model) return yield* next(e)
    return yield* next({ ...e, model: d.model, effort: d.effort })
  })
}

// ------------------------------------------------------------------ the tool (Node only)
function out(P, json, obj, lines, ok, why) {
  if (json) P.stdout.write(JSON.stringify({ ...obj, verdict: ok ? 'GO' : 'NO-GO: ' + why }) + '\n')
  else P.stdout.write([...lines, ok ? '=== GO ===' : `=== NO-GO: ${why} ===`].join('\n') + '\n')
  P.exitCode = ok ? 0 : 1
}

// `$.fs.list`'s shape, from Node: { name, kind, mtimeMs } per entry.
function listDir(fs, pathm, dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).map(e => ({ name: e.name, kind: e.isDirectory() ? 'dir' : e.isFile() ? 'file' : 'other',
    mtimeMs: e.isFile() ? fs.statSync(pathm.join(dir, e.name)).mtimeMs : 0, isLink: e.isSymbolicLink() }))
}

function pluginFiles(source) {
  const desc = 'PLAYBOOK switch: every main-loop request of a session on the model and level its block\'s heading rates (· switch)'
  const j = o => JSON.stringify(o, null, 2) + '\n'
  return {
    '.claude-plugin/marketplace.json': j({ name: MARKET, owner: { name: 'PLAYBOOK' }, description: 'The PLAYBOOK toolkit\'s Claude Code plugins',
      plugins: [{ name: PLUGIN, source: `./plugins/${PLUGIN}`, description: desc }] }),
    [`plugins/${PLUGIN}/.claude-plugin/plugin.json`]: j({ name: PLUGIN, version: VERSION, description: desc, author: { name: 'PLAYBOOK' } }),
    [`plugins/${PLUGIN}/hooks/hooks.json`]: j({ modules: ['./switch.mjs'] }),
    [`plugins/${PLUGIN}/hooks/switch.mjs`]: source,
  }
}

function writeAtomic(fs, path, text) {
  const tmp = `${path}.tmp${Date.now()}`
  fs.writeFileSync(tmp, text, 'utf8')
  for (let i = 0; ; i++) {
    try { fs.renameSync(tmp, path); return } catch (e) { if (i >= 5) throw e }
  }
}

function build(P, fs, pathm, outDir) {
  const source = fs.readFileSync(P.argv[1], 'utf8')
  const files = pluginFiles(source)
  for (const [rel, text] of Object.entries(files)) {
    const dest = pathm.join(outDir, rel)
    fs.mkdirSync(pathm.dirname(dest), { recursive: true })
    writeAtomic(fs, dest, text)
  }
  return Object.keys(files)
}

function args(argv) {
  const a = { cmd: argv[0], json: false }
  for (let i = 1; i < argv.length; i++) {
    const t = argv[i]
    if (t === '--json') a.json = true
    else if (/^--(out|prompt|opened|root)$/.test(t) && i + 1 < argv.length) a[t.slice(2)] = argv[++i]
    else a.bad = t
  }
  return a
}

async function main(P) {
  const a = args(P.argv.slice(2))
  if (typeof P.getBuiltinModule !== 'function') return out(P, a.json, { cmd: a.cmd }, ['switch: node >= 20.16 needed (process.getBuiltinModule)'], false, 'node too old')
  const fs = P.getBuiltinModule('node:fs'), pathm = P.getBuiltinModule('node:path'), os = P.getBuiltinModule('node:os')
  const usage = 'usage: node tools/pb/switch.mjs build [--out <dir>] | explain --prompt <text> [--opened <file>] [--root <dir>] | selftest  [--json]'
  if (a.bad || !['build', 'explain', 'selftest'].includes(a.cmd)) return out(P, a.json, { cmd: a.cmd }, [usage], false, a.bad ? `unknown argument ${a.bad}` : 'no command')
  if (a.cmd === 'build') {
    const dir = pathm.resolve(a.out || F.defaultOut(P.env || {}, os.homedir(), pathm.join))
    const files = build(P, fs, pathm, dir)
    return out(P, a.json, { cmd: 'build', out: dir, files }, [
      `build: files=${files.length} out=${dir}`,
      `install, once per box (claude = the client's own binary; in VS Code the extension's resources/native-binary/claude):`,
      `  claude plugin marketplace add "${dir}" && claude plugin install ${PLUGIN}@${MARKET} --scope user`], true)
  }
  if (a.cmd === 'explain') {
    if (!a.prompt) return out(P, a.json, { cmd: 'explain' }, [usage], false, 'no --prompt')
    const opened = a.opened ? `<ide_opened_file>The user opened the file ${pathm.resolve(a.opened)} in the IDE.</ide_opened_file>` : ''
    const d = await decide(F.launchOf([{ role: 'user', text: opened + a.prompt }]), pathm.resolve(a.root || P.cwd()), p => fs.readFileSync(p, 'utf8'), p => listDir(fs, pathm, p))
    return out(P, a.json, { cmd: 'explain', ...d }, [
      `explain: switched=${d.model ? 1 : 0}`,
      d.model ? `switch: ${d.id} in ${d.plan} · ${d.rating} · switch -> model=${d.model} level=${d.effort}` : `untouched: ${d.why}`], true)
  }
  return selftest(P, fs, pathm, os, a.json)
}

// ------------------------------------------------------------------ selftest, red-armed
async function selftest(P, fs, pathm, os, json) {
  const checks = [], plants = []
  const check = (name, ok) => checks.push([name, !!ok])
  const ROOT = '/w', M9 = 'milestones/m9/m9_implementation_plan.md', M8 = 'milestones/m8/m8_implementation_plan.md'
  const M7B = 'milestones/m7b/m7b_implementation_plan.md', M10 = 'milestones/m10/m10_implementation_plan.md'
  const FILES = {
    [`${ROOT}/${M9}`]: [
      '# M9 - fixture plan', '',
      '## M9-T12 · a neighbour · **BUILD** · Opus 5.5, max · switch · (FIRST)', '- Status: TODO', '',
      '```markdown', '## M9-T1 · a template inside a fence · **BUILD** · Fable 5.1, high · switch · (FIRST)', '```', '',
      '## M9-T1 · the block · **BUILD** · Sonnet 5.5, medium · switch · (AFTER M9-T12)', '- Status: TODO', '',
      '## M9-T2 · switch deleted by the lead · **BUILD** · Sonnet 5.5, high · (AFTER M9-T1)', '- Status: TODO', '',
      '## M9-T3 · a rung the map lacks · **BUILD** · Haiku 4.5, low · switch · (AFTER M9-T2)', '- Status: TODO', '',
      '## M9-T4 · another switched block · **BUILD** · Opus 5.5, xhigh · switch · (LAST)', '- Status: TODO', '',
      '## M9-T5 · a gate where the lead plays a part · **BUILD + LEAD go** · Opus 5.5, max · switch · (AFTER M9-T4)', '- Status: TODO', '',
      '## M9-T6 · Closing live walk — **the USER GATE** · Sonnet 5.5, high · switch · (AFTER M9-T5)', '- Status: TODO', '',
      '## M9-T7 · a bold word in the title and a real tag — **the USER GATE** · **JUDGE (+ one JUDGE scribe)** · Opus 5.5, max · switch · (LAST)', '- Status: TODO', '',
      '## M9-T8 · the ladder\'s lowest rung · **BUILD** · Haiku 5.5, high · switch · (AFTER M9-T7)', '- Status: TODO', '',
      '## M9-T9 · the ladder\'s top rung · **JUDGE** · Fable 5.2, xhigh · switch · (LAST)', '- Status: DEFERRED (wake: v13)', ''].join('\n'),
    [`${ROOT}/${M7B}`]: ['# M7b - a letter-suffixed milestone', '',
      '## M7b-T5 · the suffixed block · **BUILD** · Opus 5.5, max · switch · (FIRST)', '- Status: TODO', '',
      '## M7bb-T8 · a heading the plan tool does not read · **BUILD** · Fable 5.1, high · switch · (AFTER M7b-T5)', '- Status: TODO', ''].join('\n'),
    [`${ROOT}/${M10}`]: ['# M10 - the newest plan, all done', '',
      '## M10-T1 · a finished block · **BUILD** · Opus 5.5, max · switch · (FIRST)', '- Status: DONE (2026-01-01 10:00)', ''].join('\n'),
    [`${ROOT}/${M8}`]: ['# M8', '', '## M8-T1 · the other plan · **BUILD** · Fable 5.1, high · switch · (FIRST)', '- Status: TODO', ''].join('\n'),
  }
  const user = text => ({ role: 'user', text, toolUses: [] })
  const asst = text => ({ role: 'assistant', text, toolUses: [] })
  const opened = p => `<ide_opened_file>The user opened the file ${p} in the IDE. This may or may not be related to the current task.</ide_opened_file>`
  const remind = `<system-reminder>gitStatus:  M ${M8}</system-reminder>`
  const clear = [user('<local-command-caveat>The command below was run directly.</local-command-caveat>'),
    user('<command-name>/clear</command-name> <command-message>clear</command-message> <command-args></command-args>')]
  const S = {
    launch: [user(`Read ${M9} and execute M9-T1 yourself — you are the task agent, not an orchestrator.`)],
    lead: [...clear, user(remind + opened(`${ROOT}/${M9}`) + 'read this and do task T1')],
    whole: [user(opened(`${ROOT}/${M9}`) + 'read this and do task M9-T1')],
    noswitch: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T2')],
    unmapped: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T3')],
    haiku: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T8')],
    fable: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T9')],
    nolaunch: [user(opened(`${ROOT}/${M9}`) + 'what does this plan say about tests?'), asst('It says…'), user('ok, do task T1')],
    followup: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T4'), asst('Done.'), user('now do task T1')],
    leadgo: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T5')],
    boldtitle: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T6')],
    boldtitletag: [user(opened(`${ROOT}/${M9}`) + 'read this and do task T7')],
    twoids: [user(opened(`${ROOT}/${M9}`) + 'do task T1 then task T4')],
    sufwhole: [user(opened(`${ROOT}/${M7B}`) + 'read this and do task M7b-T5')],
    suflocal: [user(opened(`${ROOT}/${M7B}`) + 'read this and do task T5')],
    sufbb: [user(opened(`${ROOT}/${M7B}`) + 'read this and do task M7bb-T8')],
    noplan: [user(opened(`${ROOT}/nope.md`) + 'read this and do task T1')],
    nofile: [user('do task T1')],                                            // no .md named, none open: plan.py's default plan
    nofileunknown: [user('do task T99')],
    opened8: [user(opened(`${ROOT}/${M8}`) + 'do task T1')],                  // an open .md beats the default plan
    lower: [user(opened(`${ROOT}/${M9}`) + 'read this and do task t1')],
    lowerwhole: [user(opened(`${ROOT}/${M9}`) + 'read this and do task m9-t1')],
    twocase: [user(opened(`${ROOT}/${M9}`) + 'do task T1 then task t1')],
    prose: [user(opened(`${ROOT}/${M9}`) + 'read this and do task t1 - you are the task agent, not an orchestrator')],
    capped: Array.from({ length: TRANSCRIPT_CAP }, (_, i) => (i ? asst('…') : user(`Read ${M9} and execute M9-T1`))),
  }
  let n = 0
  const MTIME = { [`${ROOT}/${M10}`]: 400, [`${ROOT}/${M9}`]: 300, [`${ROOT}/${M8}`]: 200, [`${ROOT}/${M7B}`]: 100 }
  const fake = (messages, own) => {
    const reads = [], sid = `s${++n}`, files = { ...(own || FILES) }          // a session's own copy: the lead edits it mid-session
    const list = async dir => {                                               // `$.fs.list`: name, kind, mtimeMs per entry
      const pre = dir.replace(/\/+$/, '') + '/', seen = new Map()
      for (const k of Object.keys(files)) if (k.startsWith(pre)) {
        const rest = k.slice(pre.length), i = rest.indexOf('/')
        seen.set(i < 0 ? rest : rest.slice(0, i), i < 0 ? { kind: 'file', mtimeMs: MTIME[k] || 1 } : { kind: 'dir', mtimeMs: 0 })
      }
      if (!seen.size) throw new Error(`ENOENT ${dir}`)
      return [...seen].map(([name, e]) => ({ name, ...e, size: 1, isLink: false }))
    }
    return { reads, files, $: { session: { id: async () => sid, root: async () => ROOT, messages: async () => messages },
      fs: { read: async p => { reads.push(p); if (!(p in files)) throw new Error(`ENOENT ${p}`); return files[p] }, list } } }
  }
  let hook = null
  register((ev, h) => { if (ev === 'turn.step') hook = h })
  check('register hooks turn.step', typeof hook === 'function')
  const E = { turnId: 't', index: 0, model: 'claude-opus-5-5', effort: 'high', messageCount: 3 }
  const step = async ($, e = E) => {
    let sent = null
    const next = async function* (x) { sent = x; return { done: true } }
    const g = hook($, e, next)
    for (let r = await g.next(); !r.done; r = await g.next()) { /* no chunks */ }
    return sent
  }
  const on = (s, model, effort) => s && s.model === model && s.effort === effort
  const untouched = s => on(s, E.model, E.effort)
  const probe = async (name, want, own) => step(fake(S[name], own).$).then(s => want ? on(s, ...want) : untouched(s))
  const SONNET_MED = ['claude-sonnet-5-5', 'medium'], HAIKU = ['claude-haiku-5-5', 'high'], FABLE = ['claude-fable-5-2', 'xhigh']

  check('§14.5 launch prompt -> the rung of M9-T1', await probe('launch', SONNET_MED))
  check("lead's form (IDE plan, local id, after /clear) -> M9-T1's rung, not the fenced copy's or M9-T12's", await probe('lead', SONNET_MED))
  check('a whole id in the lead\'s form', await probe('whole', SONNET_MED))
  check("a letter-suffixed milestone's block by its whole id (`M7b-T5`) -> its rung", await probe('sufwhole', ['claude-opus-5-5', 'max']))
  check("a letter-suffixed milestone's block by its local id (`T5`) -> its rung", await probe('suflocal', ['claude-opus-5-5', 'max']))
  check('a doubled suffix (`M7bb-T8`), a heading the plan tool does not read -> untouched', await probe('sufbb'))
  check('no ` · switch` -> untouched', await probe('noswitch'))
  check('a rung RUNGS lacks (`Haiku 4.5, low`) -> untouched', await probe('unmapped'))
  check('`Haiku 5.5, high` -> claude-haiku-5-5 at high', await probe('haiku', HAIKU))
  check('`Fable 5.2, xhigh` on a deferred JUDGE block -> claude-fable-5-2 at xhigh', await probe('fable', FABLE))
  check('a type tag that names the lead\'s part (`BUILD + LEAD go`) -> the rung', await probe('leadgo', ['claude-opus-5-5', 'max']))
  check('a tag with a parenthesis and a plus (`JUDGE (+ one JUDGE scribe)`) after a bold title word -> the rung', await probe('boldtitletag', ['claude-opus-5-5', 'max']))
  check('a bold word in the title and no tag -> untouched', await probe('boldtitle'))
  check('a first prompt naming no block -> untouched, a later one ignored', await probe('nolaunch'))
  check('a follow-up naming another task -> the launch block holds', await probe('followup', ['claude-opus-5-5', 'xhigh']))
  check('two ids in the launch prompt -> untouched', await probe('twoids'))
  check('a plan that does not read -> untouched, no throw', await probe('noplan'))
  check('a transcript at the cap -> untouched', await probe('capped'))
  const FABLE51 = ['claude-fable-5-1', 'high']
  check("no .md named or open -> plan.py's default plan (the newest with open work, not the newest done one)", await probe('nofile', SONNET_MED))
  check('no .md named or open and the default plan has no heading for the id -> untouched', await probe('nofileunknown'))
  check('no .md named or open and no plan on disk -> untouched, no throw', await probe('nofile', null, {}))
  check("an open .md beats the default plan", await probe('opened8', FABLE51))
  check('a lowercase local id (`t1`) -> the rung', await probe('lower', SONNET_MED))
  check('a lowercase whole id (`m9-t1`) -> the rung', await probe('lowerwhole', SONNET_MED))
  check('one id spelt in two cases -> one id, the rung', await probe('twocase', SONNET_MED))
  check('a lowercase word with no digit after `task` (`the task agent`) is prose, not an id', await probe('prose', SONNET_MED))
  {
    const LADDER = [['Fable 5.2, xhigh', 'claude-fable-5-2', 'xhigh'], ['Fable 5.2, high', 'claude-fable-5-2', 'high'], ['Fable 5.1, high', 'claude-fable-5-1', 'high'],
      ['Opus 5.5, max', 'claude-opus-5-5', 'max'], ['Opus 5.5, xhigh', 'claude-opus-5-5', 'xhigh'], ['Opus 5.5, high', 'claude-opus-5-5', 'high'],
      ['Sonnet 5.5, high', 'claude-sonnet-5-5', 'high'], ['Sonnet 5.5, medium', 'claude-sonnet-5-5', 'medium'], ['Haiku 5.5, high', 'claude-haiku-5-5', 'high']]
    check("every rung of this repository's ladder (its `Models:` line) maps to its model and level, and RUNGS holds no other",
      LADDER.every(([w, m, l]) => on(F.mapRung(w), m, l)) && Object.keys(RUNGS).length === LADDER.length)
  }
  {
    const f = fake(S.launch)
    const sub = await step(f.$, { ...E, agentId: 'a1' })
    const main1 = await step(f.$), main2 = await step(f.$, { ...E, index: 1, effort: 'xhigh' })
    check("a sub-agent's request -> untouched", untouched(sub))
    check('every main-loop request of the session switched', on(main1, ...SONNET_MED) && on(main2, ...SONNET_MED))
    check("a switched session re-reads the plan on each main-loop request, a sub-agent's never", f.reads.length === 2)
  }
  // mid-session edits of the plan (the lead deletes ` · switch` after the launch turn switched)
  const P9 = `${ROOT}/${M9}`, T1H = '## M9-T1 · the block · **BUILD** · Sonnet 5.5, medium · switch · (AFTER M9-T12)'
  const T2H = '## M9-T2 · switch deleted by the lead · **BUILD** · Sonnet 5.5, high · (AFTER M9-T1)'
  const midway = async (name, edit) => {
    const f = fake(S[name]), first = await step(f.$)
    edit(f.files)
    const later = [await step(f.$), await step(f.$, { ...E, index: 1 })]
    return { f, first, later }
  }
  const unmarked = async () => {
    const f = fake(S.noswitch), all = [await step(f.$), await step(f.$, { ...E, index: 1 }), await step(f.$, { ...E, index: 2 })]
    return all.every(untouched) && f.reads.length === 1
  }
  const dropped = async () => {
    const { f, first, later } = await midway('launch', fs => { fs[P9] = fs[P9].replace(T1H, T1H.replace(' · switch', '')) })
    f.files[P9] = FILES[P9]                                          // put back: the dropped decision stays dropped
    const back = await step(f.$, { ...E, index: 2 })
    return on(first, ...SONNET_MED) && later.every(untouched) && untouched(back)
  }
  const deleted = async () => {
    const { first, later } = await midway('launch', fs => { fs[P9] = fs[P9].replace(T1H + '\n', '') })
    return on(first, ...SONNET_MED) && later.every(untouched)
  }
  const added = async () => {
    const { f, first, later } = await midway('noswitch', fs => { fs[P9] = fs[P9].replace(T2H, T2H.replace(' · (', ' · switch · (')) })
    return untouched(first) && later.every(untouched) && f.reads.length === 1
  }
  check('no ` · switch` -> untouched on the launch request and every later one, the plan read once', await unmarked())
  check('` · switch` deleted after the launch turn switched -> every later request untouched, put back or not', await dropped())
  check('the heading deleted mid-session -> untouched', await deleted())
  check('` · switch` added mid-session -> still untouched (the next session reads it)', await added())
  {
    const { first, later } = await midway('launch', fs => { fs[P9] = fs[P9].replace(T1H, T1H.replace('Sonnet 5.5, medium', 'Opus 5.5, xhigh')) })
    check('a new rating with ` · switch` kept -> the launch rung holds', on(first, ...SONNET_MED) && later.every(s => on(s, ...SONNET_MED)))
  }
  {
    const { first, later } = await midway('launch', fs => { fs[P9] += '## M9-T1 · a twin, unmarked · **BUILD** · Sonnet 5.5, high · (LAST)\n' })
    check('a second heading of the id added mid-session -> untouched (the miss stays a miss)', on(first, ...SONNET_MED) && later.every(untouched))
  }
  {
    const { first, later } = await midway('launch', fs => { delete fs[P9] })
    check('the plan unreadable mid-session -> untouched, no throw', on(first, ...SONNET_MED) && later.every(untouched))
  }
  check('explain reads the same decision', (await decide(F.launchOf(S.lead), ROOT, p => FILES[p])).model === 'claude-sonnet-5-5')

  const plant = async (name, fn, bug, probeFn) => {
    const saved = F[fn]
    F[fn] = bug
    let ok
    try { ok = await probeFn() } finally { F[fn] = saved }
    plants.push([name, !ok])
    check('plant red: ' + name, !ok)
  }
  await plant('the rating read off another block', 'headingFor',
    (text, id) => text.split('\n').find(l => l.startsWith('## ') && l.includes(id)) || null, () => probe('lead', SONNET_MED))
  await plant('the id and the heading read without the milestone letter', 'headingFor',
    (text, id) => {
      const whole = /^\d*M[\d.]+-/.test(id), hits = []
      for (const line of text.split(/\r?\n/)) { const h = /^## (\d*M[\d.]+)-(\S+) · /.exec(line); if (h && (whole ? `${h[1]}-${h[2]}` === id : h[2] === id)) hits.push(line) }
      return hits.length === 1 ? hits[0] : null
    }, async () => (await probe('sufwhole', ['claude-opus-5-5', 'max'])) && (await probe('suflocal', ['claude-opus-5-5', 'max'])))
  await plant('a heading without the switch segment switched', 'rungOf',
    h => { const s = h.split(' · '); const t = s.findIndex(x => /^\*\*/.test(x)); return t > 0 ? s[t + 1] : null }, () => probe('noswitch'))
  await plant('a LEAD go gate left untouched', 'rungOf',
    h => { const seg = h.split(' · ').map(x => x.trim()); const t = seg.findIndex((x, i) => i > 0 && /^\*\*[A-Z][A-Za-z-]*\*\*$/.test(x)); return t > 0 && seg[t + 2] === 'switch' && seg[t + 1] ? seg[t + 1] : null },
    () => probe('leadgo', ['claude-opus-5-5', 'max']))
  await plant('a bold title word read as the tag', 'rungOf',
    h => { const seg = h.split(' · ').map(x => x.trim()); const t = seg.findIndex((x, i) => i > 0 && /\*\*[^*]+\*\*/.test(x)); return t > 0 && seg[t + 2] === 'switch' && seg[t + 1] ? seg[t + 1] : null },
    () => probe('boldtitle'))
  await plant('an unmapped rung switched', 'mapRung',
    r => { const m = /^(.+), (\w+)$/.exec(r); return m ? { model: 'claude-' + m[1].toLowerCase().replace(/[\s.]+/g, '-'), effort: m[2] } : null },
    () => probe('unmapped'))
  await plant('the Haiku 5.5 rung dropped from RUNGS', 'mapRung',
    r => r === 'Haiku 5.5, high' ? null : (Object.prototype.hasOwnProperty.call(RUNGS, r) ? { model: RUNGS[r][0], effort: RUNGS[r][1] } : null),
    () => probe('haiku', HAIKU))
  await plant('the Fable 5.2 rung dropped from RUNGS', 'mapRung',
    r => r === 'Fable 5.2, xhigh' ? null : (Object.prototype.hasOwnProperty.call(RUNGS, r) ? { model: RUNGS[r][0], effort: RUNGS[r][1] } : null),
    () => probe('fable', FABLE))
  await plant('a session with no launch prompt switched', 'launchOf',
    msgs => { let o = null; for (const m of msgs) { const x = /opened the file (.+?) in the IDE/.exec(m.text); if (x) o = o || x[1]; const p = stripTags(m.text).trim(); if (m.role === 'user' && F.idsOf(p).length) return { prompt: p, opened: o, raw: m.text } } return null },
    () => probe('nolaunch'))
  await plant('the default plan taken without the open-work test (the newest, done or not)', 'defaultPlan',
    async (root, list, read) => { const ds = await list(`${root}/milestones`); let best = null; for (const d of ds) for (const f of await list(`${root}/milestones/${d.name}`)) if (!best || f.mtimeMs > best.m) best = { m: f.mtimeMs, p: `milestones/${d.name}/${f.name}` }; return best && best.p }, () => probe('nofile', SONNET_MED))
  await plant('no default plan (a launch with no .md open left untouched)', 'defaultPlan', async () => null, () => probe('nofile', SONNET_MED))
  await plant('the open .md ignored for the default plan', 'planOf', l => { const m = [...new Set(l.prompt.match(/[^\s'"`«»()<>]+\.md\b/g) || [])]; return m.length === 1 ? m[0] : null }, () => probe('opened8', FABLE51))
  await plant('an id read in capitals only (`t1` untouched)', 'idsOf',
    p => [...new Set([...p.matchAll(/\b(?:[Tt]ask|[Ee]xecute)\s+([A-Z0-9][\w.-]*)/g)].map(m => m[1].replace(/[.-]+$/, '')))],
    async () => (await probe('lower', SONNET_MED)) && (await probe('lowerwhole', SONNET_MED)))
  await plant('a lowercase word after `task` read as an id (`the task agent`)', 'idsOf',
    p => [...new Set([...p.matchAll(/\b(?:[Tt]ask|[Ee]xecute)\s+([A-Za-z0-9][\w.-]*)/g)].map(m => m[1].toLowerCase().replace(/[.-]+$/, '')))], () => probe('prose', SONNET_MED))
  await plant('one id in two cases counted as two', 'idsOf',
    p => [...new Set([...p.matchAll(/\b(?:[Tt]ask|[Ee]xecute)\s+([A-Za-z0-9][\w.-]*)/g)].map(m => m[1].replace(/[.-]+$/, '')).filter(i => /^[A-Z0-9]/.test(i) || /\d/.test(i)))], () => probe('twocase', SONNET_MED))
  await plant('the heading matched with the case kept', 'headingFor',
    (text, id) => {
      const whole = /^\d*M[\d.]+[a-z]?-/.test(id), hits = []
      for (const line of text.split(/\r?\n/)) { const h = /^## (\d*M[\d.]+[a-z]?)-(\S+) · /.exec(line); if (h && (whole ? `${h[1]}-${h[2]}` === id : h[2] === id)) hits.push(line) }
      return hits.length === 1 ? hits[0] : null
    }, async () => (await probe('lower', SONNET_MED)) && (await probe('lowerwhole', SONNET_MED)))
  await plant('a rung of the ladder mapped to the wrong level', 'mapRung',
    r => Object.prototype.hasOwnProperty.call(RUNGS, r) ? { model: RUNGS[r][0], effort: r === 'Opus 5.5, max' ? 'xhigh' : RUNGS[r][1] } : null,
    () => probe('leadgo', ['claude-opus-5-5', 'max']))
  await plant('the local id resolved in another plan than the opened one', 'planOf',
    l => (/(\S+_implementation_plan\.md)/.exec(l.raw) || [])[1] || l.opened, () => probe('lead', SONNET_MED))

  const inside = (dir, root) => { const r = pathm.relative(root, dir); return r === '' || (!r.startsWith('..') && !pathm.isAbsolute(r)) }
  const defOut = () => !inside(pathm.resolve(F.defaultOut({}, '/home/u', pathm.join)), pathm.resolve('/w/proj')) &&
    F.defaultOut({ CLAUDE_CONFIG_DIR: '/cfg' }, '/home/u', pathm.join) === pathm.join('/cfg', PLUGIN + '-src') &&
    F.defaultOut({}, '/home/u', pathm.join) === pathm.join('/home/u', '.claude', PLUGIN + '-src')
  check("build's default folder is the client's own, beside no checkout", defOut())
  const again0 = F.again
  await plant('the kept decision never re-read (still switched after the edit)', 'again', async d => d, dropped)
  await plant('a re-read that treats a missing heading as still switch', 'again',
    async (d, read) => { if (!d || !d.model) return d; const h = F.headingFor(String(await read(d.plan)), d.id); return !h || F.rungOf(h) ? d : { why: 'dropped' } },
    deleted)
  await plant('a re-read that adds a switch the first read did not', 'again',
    async (d, read) => {
      if (d && !d.model && d.plan && d.id) { const h = F.headingFor(String(await read(d.plan)), d.id), r = h && F.rungOf(h), to = r && F.mapRung(r); return to ? { ...d, ...to } : d }
      return again0(d, read)
    }, added)
  await plant('build\'s folder inside the checkout', 'defaultOut', (env, home, join) => join('/w/proj', '.claude', PLUGIN), defOut)

  // the file itself: what the client refuses to load, and the folder `build` writes
  const self = fs.readFileSync(P.argv[1], 'utf8')
  check('no import of any kind (the client loads none)', !/^\s*import[\s{*'"]/m.test(self) && !new RegExp('\\bimport\\s*\\(').test(self) && !self.includes('import' + '.meta'))
  const tmp = fs.mkdtempSync(pathm.join(os.tmpdir(), 'switch_'))
  try {
    const files = build(P, fs, pathm, tmp)
    const rd = r => fs.readFileSync(pathm.join(tmp, r), 'utf8')
    const mk = JSON.parse(rd('.claude-plugin/marketplace.json')), pj = JSON.parse(rd(`plugins/${PLUGIN}/.claude-plugin/plugin.json`))
    const hk = JSON.parse(rd(`plugins/${PLUGIN}/hooks/hooks.json`))
    check('build writes the marketplace, the manifest, hooks.json and the module', files.length === 4 && mk.plugins[0].name === pj.name &&
      hk.modules[0] === './switch.mjs' && rd(`plugins/${PLUGIN}/hooks/switch.mjs`) === self)
  } finally { fs.rmSync(tmp, { recursive: true, force: true }) }

  const failed = checks.filter(c => !c[1])
  const red = plants.filter(p => p[1]).length
  const ok = checks.length > 0 && !failed.length && red === plants.length && plants.length === 22
  out(P, json, { cmd: 'selftest', checks: checks.length, failed: failed.map(c => c[0]), plants_red: red, plants: plants.length }, [
    `selftest: checks=${checks.length} passed=${checks.length - failed.length} failed=${failed.length} · plants red ${red}/${plants.length}`,
    ...failed.map(c => `  FAIL ${c[0]}`)], ok, failed.length ? `${failed.length} failed` : 'a plant stayed green')
}

const NODE = globalThis.process
if (NODE && NODE.versions && NODE.versions.node && /(^|[\\/])switch\.mjs$/.test(String(NODE.argv[1] || ''))) {
  main(NODE).catch(e => { NODE.stdout.write(`=== NO-GO: switch.mjs stopped: ${e && e.message} ===\n`); NODE.exitCode = 1 })
}
