/**
 * Magic Caster Alternate Repeat benchmark (MC-04, #47).
 *
 * This is a vitest file for a LayerBench checkout: `run.sh` copies it into `packages/core/src/` of
 * a pinned LayerBench commit, runs it and copies `results.json` back. It changes nothing in
 * LayerBench, and it is not part of this repository's own test suite.
 *
 * What it does: builds Magic Romak (the reference), Magic Caster with a literal-repeat-only
 * thumb (the baseline) and the three candidate rule sets, types the same corpora on each with the
 * LayerBench simulator and scores them with the Layouts Doc rules. Every rule is also measured on
 * its own, added to the baseline. The Caster letter tables below are the ones of
 * `zmk/definitions/layouts/caster.dtsi`; `zmk/tests/test_alt_repeat_benchmark.py` keeps them equal.
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { it } from 'vitest';
import { corpusStream, mixCorpora, type Corpus } from './corpus/corpus.js';
import { compileLayout } from './layout/compile.js';
import { bundledLayout } from './layouts/index.js';
import { evaluate } from './rules/engine.js';
import { layoutsDoc } from './rules/presets.js';
import { Simulator } from './sim/resolver.js';

const LAYERBENCH = process.env.LAYERBENCH_ROOT ?? '';
const OUT = process.env.ALT_REPEAT_OUT ?? '';
const COMMIT = process.env.LAYERBENCH_COMMIT ?? 'unknown';
const SAMPLE = Number(process.env.ALT_REPEAT_SAMPLE ?? 100_000);

// ---------------------------------------------------------------------------------------------
// Rules
// ---------------------------------------------------------------------------------------------

type Binding = Record<string, unknown>;
const kp = (symbol: string): Binding => ({ kind: 'kp', symbol });
/** An accent typed on Alpha 2 carries a tag, which the accent-specific branches match on. */
const TAG = 'alpha2';
const ACCENTS = ['á', 'à', 'ã', 'â', 'ó', 'õ', 'ô', 'é', 'ê', 'í', 'ú'];
const taggedAccent = (symbol: string): Binding => ({ kind: 'macro', symbols: symbol, tag: TAG });

interface Trigger {
  afterAny: string[];
  afterTags?: string[];
  binding: Binding;
}
const after = (letters: string, out: string): Trigger => ({ afterAny: [...letters], binding: kp(out) });

/** The seven rules of the issue's matrix, then the Romak rules measured on their own. */
const RULES: Record<string, Trigger[]> = {
  A_H: [after('a', 'h')],
  Y_C: [after('y', 'c')],
  I_APOS: [after('I', "'")],
  R_L: [after('r', 'l')],
  H_R: [after('h', 'r')],
  L_H: [after('l', 'h')],
  G_S: [after('g', 's')],
  // After an accent or `qu` typed on Alpha 2: x after a, e, o; e after í; ê after u.
  ACCENT: [
    { afterAny: ['á', 'à', 'ã', 'â', 'ó', 'õ', 'ô', 'é', 'ê'], afterTags: [TAG], binding: kp('x') },
    { afterAny: ['í'], afterTags: [TAG], binding: kp('e') },
    { afterAny: ['u', 'ú'], afterTags: [TAG], binding: taggedAccent('ê') },
  ],
  // After v, x or j the next key is nearly always an accented vowel: arm Alpha 2 again.
  VXJ: [{ afterAny: ['v', 'x', 'j'], binding: { kind: 'sl', layer: 'alpha2' } }],
  // Romak's `'` → v, for English contractions ('ve).
  APOS_V: [after("'", 'v')],
};

/** How often each rule's pair occurs in the text: the most its key could be used. */
const PATTERNS: Record<string, RegExp> = {
  A_H: /ah/gi,
  Y_C: /yc/gi,
  I_APOS: /I'/g,
  R_L: /rl/gi,
  H_R: /hr/gi,
  L_H: /lh/gi,
  G_S: /gs/gi,
  ACCENT: /[áàãâóõôéê]x|íe|(?:qu|ú)ê/gi,
  VXJ: /[vxj][áàãâéêíóõôú]/gi,
  APOS_V: /'v/gi,
};

const CONSERVATIVE = ['A_H', 'Y_C', 'I_APOS'];
const BALANCED = [...CONSERVATIVE, 'R_L', 'H_R'];
const AGGRESSIVE = [...BALANCED, 'L_H', 'G_S'];
const MATRIX = ['A_H', 'Y_C', 'I_APOS', 'R_L', 'H_R', 'L_H', 'G_S'];

// ---------------------------------------------------------------------------------------------
// Layouts
// ---------------------------------------------------------------------------------------------

/** Magic Caster letters by position (zmk/definitions/layouts/caster.dtsi). */
export const CASTER_ALPHA1: Record<string, string> = {
  LTR: 'g', LTM: 'd', LTI: 'l', RTI: 'p', RTM: 'o', RTR: 'u',
  LHP: 'c', LHR: 's', LHM: 't', LHI: 'r', RHI: 'n', RHM: 'e', RHR: 'a', RHP: 'i',
  LBR: 'f', LBM: 'm', LBI: 'H*', RBI: 'b', RBM: ',', RBR: '.',
};
export const CASTER_ALPHA2: Record<string, string> = {
  LTR: 'q', LTM: 'qu', LTI: 'x', RTI: 'ã', RTM: 'ó', RTR: 'ú',
  LHP: 'y', LHR: 'z', LHM: 'w', LHI: 'k', RHI: 'õ', RHM: 'é', RHR: 'á', RHP: 'í',
  LBR: 'j', LBM: 'ç', LBI: 'V*', RBI: 'ô', RBM: 'ê', RBR: 'â',
};

/** Magic Romak, as LayerBench bundles it: the reference. */
function romak(): any {
  return structuredClone(bundledLayout('magic-romak'));
}

/** Magic Caster: Magic Romak's behaviors on the Caster letter tables, and the given rules on L1. */
function caster(id: string, name: string, rules: string[], a2Repeat = true): any {
  const rom = romak();
  const out = structuredClone(rom);
  const layer = (l: any, lid: string) => l.layers.find((x: any) => x.id === lid).bindings;
  const [r1, r2, rc] = [layer(rom, 'alpha1'), layer(rom, 'alpha2'), layer(rom, 'ccedil')];
  const [a1, a2, cc] = [layer(out, 'alpha1'), layer(out, 'alpha2'), layer(out, 'ccedil')];

  // Alpha 1: plain letters keep the hold the position has (home row mods, GUI) and change the tap.
  for (const [pos, ch] of Object.entries(CASTER_ALPHA1)) {
    if (ch === 'H*' || pos === 'RBM' || pos === 'RBR') continue;
    a1[pos] = r1[pos].kind === 'hold_tap' ? { ...r1[pos], tap: kp(ch) } : kp(ch);
  }
  a1.LBI = { ...r1.LBI, tap: r1.RBI.tap }; // H*: Romak's magic key under the left index GUI hold
  a1.RBI = { ...r1.RBI, tap: kp('b') };
  // Alpha 2: Romak's accent macros (tagged) and letters, moved to the Caster positions.
  const a2from: Record<string, string> = {
    LTR: 'LTR', LTM: 'LTM', LTI: 'LHM', LHP: 'LHP', LHR: 'LHR', LHM: 'LHI', LHI: 'LTI',
    LBR: 'LBR', LBM: 'LBM', LBI: 'LBI', RTI: 'RHI', RTM: 'RTM', RTR: 'RTR', RHI: 'RBI',
    RHM: 'RHR', RHR: 'RHM', RHP: 'RHP', RBI: 'RTI', RBM: 'RBR', RBR: 'RBM',
  };
  for (const [to, from] of Object.entries(a2from)) a2[to] = structuredClone(r2[from]);
  a2.L1 = kp("'"); // apostrophe, underscore (L0), Space (R0) and the literal repeat on R1
  a2.R1 = a2Repeat ? structuredClone(r2.L1) : { kind: 'none' };
  // Ç extension: ã on the right index top, õ on its home; o u a , . fall through, ão/ões are gone.
  for (const k of Object.keys(cc)) if (k !== '*' && k !== 'L1') delete cc[k];
  for (const k of ['LTR', 'LTM', 'LTI', 'LHP', 'LHR', 'LHM', 'LHI', 'LBR', 'LBM', 'LBI', 'RHM', 'RHP', 'RBI', 'L0', 'R0', 'R1'])
    cc[k] = { kind: 'none' };
  for (const k of ['RTM', 'RTR', 'RHR', 'RBM', 'RBR']) cc[k] = { kind: 'trans' };
  cc.RTI = kp('ã');
  cc.RHI = kp('õ');

  const triggers = rules.flatMap((r) => RULES[r]);
  // Branches that need the tag go first, as in the keymap: a tagged accent beats a plain letter.
  triggers.sort((x, y) => Number(Boolean(y.afterTags)) - Number(Boolean(x.afterTags)));
  a1.L1 = { kind: 'adaptive', default: { kind: 'key_repeat' }, triggers: structuredClone(triggers) };
  out.id = id;
  out.name = name;
  return out;
}

interface Variant {
  id: string;
  label: string;
  group: 'reference' | 'baseline' | 'candidate' | 'single' | 'extra' | 'tap';
  rules: string[] | null; // null: the bundled Magic Romak
  /** False: no literal repeat on Alpha 2, so a doubled letter the alt repeat key cannot type is tapped twice. */
  a2Repeat?: boolean;
}

function variants(): Variant[] {
  const only = (process.env.ALT_REPEAT_GROUPS ?? '').split(',').filter(Boolean);
  const v: Variant[] = [
    { id: 'romak', label: 'Magic Romak (reference)', group: 'reference', rules: null },
    { id: 'baseline', label: 'Caster, literal repeat only', group: 'baseline', rules: [] },
    { id: 'conservative', label: 'Conservative', group: 'candidate', rules: CONSERVATIVE },
    { id: 'balanced', label: 'Balanced', group: 'candidate', rules: BALANCED },
    { id: 'aggressive', label: 'Aggressive', group: 'candidate', rules: AGGRESSIVE },
  ];
  for (const r of MATRIX) v.push({ id: `+${r}`, label: `baseline + ${r}`, group: 'single', rules: [r] });
  for (const r of ['ACCENT', 'VXJ', 'APOS_V'])
    v.push({ id: `+${r}`, label: `baseline + ${r}`, group: 'single', rules: [r] });
  // Each candidate with the independent Romak rules added on top.
  for (const [cid, set] of [['conservative', CONSERVATIVE], ['balanced', BALANCED], ['aggressive', AGGRESSIVE]] as const) {
    for (const extra of [['ACCENT'], ['VXJ'], ['ACCENT', 'VXJ'], ['ACCENT', 'VXJ', 'APOS_V']])
      v.push({ id: `${cid}+${extra.join('+')}`, label: `${cid} + ${extra.join(' + ')}`, group: 'extra', rules: [...set, ...extra] });
  }
  // The same rules where a doubled letter that loses the alt repeat key is tapped twice instead of
  // going through Alpha 2's literal repeat.
  for (const [id, rules] of [['baseline', []], ['conservative', CONSERVATIVE], ['balanced', BALANCED], ['aggressive', AGGRESSIVE], ...MATRIX.map((r) => [`+${r}`, [r]] as const)] as const)
    v.push({ id: `${id}|tap`, label: `${id}, doubles tapped twice`, group: 'tap', rules: [...rules], a2Repeat: false });
  return only.length ? v.filter((x) => only.includes(x.group)) : v;
}

// ---------------------------------------------------------------------------------------------
// Corpora
// ---------------------------------------------------------------------------------------------

function load(id: string): Corpus {
  const root = `${LAYERBENCH}/apps/web/public/corpora/${id}`;
  const manifest = JSON.parse(readFileSync(`${root}/manifest.json`, 'utf8'));
  return { ...manifest, id, sample: readFileSync(`${root}/sample.txt`, 'utf8'), custom: false };
}
const sha = (p: string) => createHash('sha256').update(readFileSync(p)).digest('hex').slice(0, 16);

// ---------------------------------------------------------------------------------------------
// Measurement
// ---------------------------------------------------------------------------------------------

const LETTER = /\p{L}/u;
const THUMBS = new Set(['LT', 'RT']);

function measure(layout: any, stream: string, caseMode: 'fold' | 'model') {
  const compiled = compileLayout(layout);
  const ruleSet = layoutsDoc();
  const sim = new Simulator(compiled, {
    caseMode,
    crossWord: ruleSet.globals.cross_word ?? 'reset',
    maxSymbols: SAMPLE,
    collectEvents: true,
  }).run(stream);
  const { results } = evaluate(sim.tables, compiled, ruleSet);
  const value = (id: string) => results.find((r: any) => r.id === id)?.value as number;
  const s = sim.tables.stats;
  const usage = sim.tables.travel.usage as Record<string, number>;
  const total = Object.values(usage).reduce((a, b) => a + b, 0);
  const thumbs = Object.entries(usage).filter(([f]) => THUMBS.has(f)).reduce((a, [, n]) => a + n, 0);

  // One pass over the presses: which key typed each doubled letter, what the alt repeat key typed.
  const l1 = compiled.positions.findIndex((p: any) => p.id === 'L1');
  const r1 = compiled.positions.findIndex((p: any) => p.id === 'R1');
  const doubled: Record<string, Record<string, number>> = {};
  const altRepeat: Record<string, number> = {}; // "prev→out" for each press of the alt repeat key
  const thumbPresses: Record<string, number> = {};
  let prev = '';
  for (const e of sim.events ?? []) {
    if (e.kind === 'hold_release') continue;
    const id = compiled.positions[e.pos]?.id as string;
    if (['L1', 'L0', 'R0', 'R1'].includes(id)) {
      const name = `${id} ${compiled.layers[e.layer]?.name ?? ''}`;
      thumbPresses[name] = (thumbPresses[name] ?? 0) + 1;
    }
    const layerName = compiled.layers[e.layer]?.name ?? '';
    const isRepeat = e.label.includes('⟳');
    if (e.pos === l1 && layerName === 'Alpha 1') {
      const out = e.symbols.length ? e.symbols : '[Alpha 2]';
      const last = prev.slice(-1);
      const key = `${last}→${out}`;
      altRepeat[key] = (altRepeat[key] ?? 0) + 1;
    }
    if (e.symbols.length === 1 && LETTER.test(e.symbols) && e.symbols === prev.slice(-1)) {
      const how =
        isRepeat && e.pos === l1 ? 'alt repeat key' : isRepeat && e.pos === r1 ? 'Alpha 2 repeat' : isRepeat ? 'repeat' : 'tapped twice';
      const bucket = (doubled[e.symbols.toLowerCase()] ??= {});
      bucket[how] = (bucket[how] ?? 0) + 1;
    }
    if (e.symbols.length) prev = e.symbols === ' ' ? '' : e.symbols;
  }
  const text = stream.slice(0, s.symbols + s.space_presses);
  const potential = Object.fromEntries(
    Object.entries(PATTERNS).map(([rule, re]) => [rule, (text.match(re) ?? []).length]),
  );
  return {
    symbols: s.symbols,
    words: s.words,
    potential,
    effort: value('effort'),
    sfb: value('sfb'),
    sfs: value('sfs'),
    alternation: value('alternation'),
    repeats: value('repeats'),
    fingerSpeed: value('finger_speed'),
    thumbPresses,
    rolls: value('rolls'),
    redirect: value('redirect'),
    keystrokes: s.keystrokes,
    pressesPer100: (100 * s.keystrokes) / s.symbols,
    layerTapsPer100: value('layer_taps_per_100'),
    oneShots: s.one_shot_activations,
    wastedOneShots: s.wasted_one_shots,
    thumbShare: (100 * thumbs) / total,
    fingerUsage: Object.fromEntries(Object.entries(usage).map(([f, n]) => [f, (100 * n) / total])),
    adaptivePresses: s.adaptive_presses,
    adaptiveHits: s.adaptive_trigger_hits,
    altRepeat,
    doubled,
    unproducible: Object.fromEntries(s.unproducible),
  };
}

it('benchmark', () => {
  const pt = load('pt-br-general');
  const en = load('en-general');
  const mix = mixCorpora([[pt, 50], [en, 50]]);
  const corpora: [string, Corpus][] = [['pt', pt], ['en', en], ['mix', mix]];
  const out: any = {
    layerbench: COMMIT,
    sample: SAMPLE,
    ruleSet: 'layouts_doc',
    textClass: 'letters',
    universe: 'no_space',
    corpora: Object.fromEntries(
      corpora.map(([k, c]) => [k, { id: c.id, name: c.name, symbolsAvailable: c.symbols, words: c.words, sha256: c.id.startsWith('mix') ? undefined : sha(`${LAYERBENCH}/apps/web/public/corpora/${c.id}/sample.txt`) }]),
    ),
    rules: Object.fromEntries(Object.entries(RULES).map(([k, t]) => [k, t.map((x) => ({ after: x.afterAny.join(''), tagged: Boolean(x.afterTags), outputs: (x.binding as any).symbol ?? (x.binding as any).kind }))])),
    sets: { conservative: CONSERVATIVE, balanced: BALANCED, aggressive: AGGRESSIVE },
    runs: [] as any[],
  };
  for (const v of variants()) {
    const layout = v.rules === null ? romak() : caster(v.id, v.label, v.rules, v.a2Repeat ?? true);
    for (const caseMode of ['fold', 'model'] as const) {
      for (const [ck, c] of corpora) {
        const stream = corpusStream(c, caseMode, 'letters');
        out.runs.push({ variant: v.id, label: v.label, group: v.group, rules: v.rules, caseMode, corpus: ck, ...measure(layout, stream, caseMode) });
      }
    }
  }
  if (OUT) writeFileSync(OUT, `${JSON.stringify(out, null, 1)}\n`);
}, 1_800_000);
