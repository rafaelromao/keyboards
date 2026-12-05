# Magic Caster alternate repeat: benchmark and selected rules

Issue [#47 (MC-04)](https://github.com/rafaelromao/keyboards/issues/47). **Status: approved by the owner (Conservative set, below).**
The firmware carries the approved rules; changing the
set is one table (see [Changing the rules](#changing-the-rules)). Magic Romak is unchanged.

The recorded benchmark results use the original accent positions (ã on the right index top, õ on home). The benchmark inputs now follow the swapped positions in the firmware; the historical results have not been rerun.

## Recommendation (approved)

The **Conservative set** for Magic Caster, with V/X/J → Alpha 2 and the shared accent-specific repeat kept as they are:

| Rule | Decision | Why |
|---|---|---|
| A → H | **yes** | Lowers effort a little in both languages (PT+EN −0.08), under either doubled-letter assumption. Takes `aa` (4 to 5 per 100k symbols) off the alt repeat key. |
| Y → C | **yes** | Neutral in the model (±0.01 effort, 0 to 11 uses per 100k). It is the Caster counterpart of Romak's Y → D and costs only the rare `yy`. Its benefit, avoiding the left-pinky Y then C pair, is not visible to the model. |
| Shifted I → ' | **yes** | Lowers effort in English (−0.07, 18 to 21 uses per 100k), nothing in Portuguese. `ii` stays a literal repeat; only the shifted `I` changes. |
| Accent-specific repeat | **keep** (shared, unchanged: `a2_alt_repeat` in `zmk/features/adaptive.dtsi`, on the `ALTREP2` layer that accents and `qu` arm) | −0.27 effort in Portuguese (28 uses per 100k), 0 in English, no conflicts. |
| V/X/J → Alpha 2 | **keep** (shared, unchanged) | The model never picks it (128 PT pairs per 100k are available), so no gain is measured. V, X and J never double, so it displaces no literal repeat. |
| R → L | not adopted | The sign flips with the doubled-letter assumption: PT+EN +0.38 effort / +0.094 SFB when `rr` goes through Alpha 2's repeat, −0.72 / −0.035 when `rr` is tapped twice. It displaces 130 PT and 98 EN `rr` per 100k symbols for 11 and 63 uses. |
| H → R | not adopted | EN only (74 uses, PT 1). Trades +0.20 effort for −0.04 SFB under both assumptions. |
| L → H | not adopted | Strongest Portuguese gain (SFB −0.169, 190 uses, avoids `lh`) but displaces 547 English `ll` per 100k symbols: PT+EN +1.43 effort, SFB +0.221 (Alpha 2 repeat) or −0.107 (tap twice). |
| G → S | not adopted | EN only (62 uses). +0.26 effort for −0.03 to −0.04 SFB. |
| Y → D, H → ões | not carried | As the issue asks; Romak keeps them. |

The three candidates share Conservative's rules, so what separates them is R → L, H → R, L → H and G → S. Those four are the
owner's call: they trade a small effort rise for a small SFB fall, and R → L and L → H swing with a habit the model cannot know, namely
how a doubled letter is typed once the alt repeat key is spoken for. If the owner types `rr` and `ll` by tapping twice, Balanced
(−0.64 effort, −0.075 SFB in PT+EN) has the lowest effort of the candidates (Aggressive has the lowest SFB, −0.222, but +1.06 effort); if the owner uses Alpha 2's repeat for them, Balanced is worse than the baseline
(+0.48, +0.056) and Conservative is the best. Conservative is the only set that is neutral or better under both.

Differences in effort are small: the largest, Aggressive in English, is 3.4 on about 359 (1%), while Conservative moves effort by 0.1 in 369. SFB moves more in relative terms: Aggressive raises English SFB from 0.810% to 1.370% when displaced doubles go through Alpha 2's repeat.

## What was measured

[LayerBench](https://github.com/rafaelromao/layerbench) (the owner's analyzer, commit `bf080e37`) types a text on a keymap with the
one-shot layers, adaptive and repeat keys of the ZMK keymap and scores the key presses with the Keyboard Layouts Doc definitions.
Nothing in LayerBench was changed. `scripts/alt-repeat-benchmark/run.sh` clones it at that commit into a scratch directory, adds
`benchmark.test.ts`, runs it and writes `results.json`; `report.py` turns `results.json` into the tables below.

```sh
scripts/alt-repeat-benchmark/run.sh                 # about 4 minutes; needs git, Node 22+ and pnpm 11+
python3 scripts/alt-repeat-benchmark/report.py      # prints the results block of this page
```

- **Layouts.** *Magic Romak* is LayerBench's bundled layout, untouched. *Caster, literal repeat only* is Magic Romak's behaviors on the
  Caster letter tables of `zmk/definitions/layouts/caster.dtsi` (a test keeps the two equal): Alpha 1 `g d l / p o u`, `c s t r / n e a i`,
  `f m H* / b , .`; Alpha 2 `q qu x / ã ó ú`, `y z w k / õ é á í`, `j ç V* / ô ê â`; Ç extension with only `ã` and `õ`; Alpha 2 thumbs
  apostrophe, underscore, Space and literal repeat on R1; the alt repeat key on Alpha 1 L1 repeating the last key. H* and V* are Romak's
  magic and reversed magic keys on their Caster positions. The three *candidates* add the rules of the issue's matrix to that key and nothing else.
- **Corpora.** Leipzig Corpora Collection, news 2023, 30k sentences each (the texts LayerBench ships), identical for every layout:
  Portuguese `pt-br-general`, English `en-general`, and a balanced bilingual mix of the two (sentences interleaved 50/50, capped at 1.5M
  characters). Sizes and hashes are in the first table below.
- **Settings.** Layouts Doc rules, letters only (the letters, `, . ' ; / - ? !`, no digits or symbols), space not counted, the first
  100,000 symbols of each text. Every layout is typed twice, case folded and case modelled (capitals typed with Shift, caps word and the
  shifted Alpha 2); the text is normalized by LayerBench's `letters` class (NFC, lowercased when folded, curly quotes and dashes mapped to `'` and `-`, everything but letters, `, . ' ; / - ? !` and the languages' own marks dropped, whitespace runs collapsed to one space); the tables use case modelled unless they say otherwise, because shifted I → ' needs capitals.
- **Reference check.** The reference screenshot (Portuguese, 100k symbols, Layouts Doc letters only) is reproduced by the *Caster literal repeat*
  row, not by the Romak one, to within 0.1% on Effort (368.04 against 368.29), within 0.05 points on SFS (7.55 against 7.50), exactly on layer taps (5.37) and
  within 0.4 points on alternation (52.80 against 53.19). SFB is 1.39 here against 1.09 in the screenshot; the cause is not known (the screenshot's exact LayerBench
  version and layout file are not recorded). The comparison matters for effort and the rest, not for SFB in absolute terms; every other
  figure is a difference between runs of this model.
- **Doubled letters.** A doubled letter is typed by the alt repeat key when it can, the way the baseline does. When a rule takes that
  key away (`rr` once R → L exists), LayerBench lets it go through Alpha 2's literal repeat (R0 then R1). The same runs are repeated
  with that repeat removed, so the displaced doubles are tapped twice (`|tap` variants in `results.json`). The two are the bounds of
  what a typist might do.
- **Independent studies.** Every rule is also run alone on the baseline; accent-specific repeat and V/X/J → Alpha 2 are run alone and
  on top of each candidate; the rule ' → V, which LayerBench's Magic Romak has and the ZMK keymap does not, is measured for reference.
- **Sample size.** The single rules and candidates are repeated at 500k symbols; effort agrees to within 0.2 and SFB to within 0.015, with the same sign for every change above 0.05 effort or 0.02 SFB.

## Results

<!-- results:begin -->
_Generated by `scripts/alt-repeat-benchmark/report.py` from `results.json` (LayerBench `bf080e3`, 100000 symbols per run)._

#### Corpora and settings

| Key | Corpus | Symbols in sample.txt | Words | sha256 of sample.txt (first 16) |
|---|--:|--:|--:|--:|
| pt | Português — notícias 2023 (Leipzig) | 813594 | 158804 | 082b93c34d60a926 |
| en | English — news 2023 (Leipzig) | 831614 | 168182 | da30ff2243ffb2d1 |
| mix | Mix | 1499870 | 248437 | sentences interleaved 50/50 |

Rule set `layouts_doc`, text class `letters`, space `no_space`, 100000 symbols typed per run.

#### Reference check

Portuguese, case folded, letters only, Layouts Doc rules, 100k symbols.

| Metric | Reference screenshot | Caster literal repeat (this run) | Magic Romak (this run) |
|---|--:|--:|--:|
| Effort | 368.29 | 368.04 | 344.64 |
| SFB % | 1.09 | 1.39 | 1.70 |
| SFS % | 7.50 | 7.55 | 7.79 |
| Alternation % | 53.19 | 52.80 | 40.26 |
| Layer taps per 100 symbols | 5.37 | 5.37 | 5.31 |

#### Layouts side by side (case modelled)


**PT**

| Layout | Effort | SFB % | SFS % | Alternation % | Presses /100 symbols | One-shot layer activations /100 | Thumb share of presses % |
|---|--:|--:|--:|--:|--:|--:|--:|
| Magic Romak (reference) | 354.72 | 1.673 | 7.94 | 40.25 | 126.07 | 5.31 | 22.3 |
| Caster, literal repeat only | 378.13 | 1.390 | 7.69 | 52.86 | 126.77 | 5.37 | 22.2 |
| Conservative | 378.09 | 1.391 | 7.69 | 52.87 | 126.76 | 5.36 | 22.2 |
| Balanced | 378.67 | 1.514 | 7.69 | 52.88 | 126.89 | 5.49 | 22.2 |
| Aggressive | 378.77 | 1.345 | 7.61 | 53.18 | 126.91 | 5.51 | 22.4 |

**EN**

| Layout | Effort | SFB % | SFS % | Alternation % | Presses /100 symbols | One-shot layer activations /100 | Thumb share of presses % |
|---|--:|--:|--:|--:|--:|--:|--:|
| Magic Romak (reference) | 365.30 | 1.304 | 6.67 | 30.80 | 129.18 | 5.59 | 24.3 |
| Caster, literal repeat only | 358.60 | 0.810 | 6.95 | 41.24 | 129.22 | 5.64 | 24.3 |
| Conservative | 358.46 | 0.815 | 6.93 | 41.25 | 129.19 | 5.60 | 24.3 |
| Balanced | 358.98 | 0.795 | 6.94 | 41.50 | 129.29 | 5.70 | 24.5 |
| Aggressive | 362.04 | 1.370 | 6.99 | 41.59 | 129.86 | 6.27 | 24.9 |

**PT+EN**

| Layout | Effort | SFB % | SFS % | Alternation % | Presses /100 symbols | One-shot layer activations /100 | Thumb share of presses % |
|---|--:|--:|--:|--:|--:|--:|--:|
| Magic Romak (reference) | 361.10 | 1.525 | 7.31 | 35.55 | 127.52 | 5.45 | 23.2 |
| Caster, literal repeat only | 369.18 | 1.135 | 7.31 | 47.42 | 127.90 | 5.51 | 23.2 |
| Conservative | 369.07 | 1.136 | 7.30 | 47.44 | 127.88 | 5.49 | 23.2 |
| Balanced | 369.65 | 1.191 | 7.30 | 47.59 | 128.00 | 5.60 | 23.3 |
| Aggressive | 371.35 | 1.386 | 7.30 | 47.79 | 128.30 | 5.91 | 23.6 |

#### Change against the Caster literal-repeat baseline, under both doubled-letter assumptions (case modelled; effort / SFB %)

A doubled letter the alt repeat key can no longer repeat (for example `rr` once R → L exists) is typed either through Alpha 2's literal repeat (R0 then R1, a thumb pair that counts as a same-finger bigram) or by tapping the key twice. Which one the typist uses decides the sign of several rules, so both are primary results.

| Rule set / rule | A2 repeat: PT | A2 repeat: EN | A2 repeat: PT+EN | tap twice: PT | tap twice: EN | tap twice: PT+EN |
|---|--:|--:|--:|--:|--:|--:|
| Conservative | -0.04 / +0.001 | -0.15 / +0.005 | -0.11 / +0.001 | -0.05 / +0.000 | -0.19 / -0.002 | -0.12 / +0.000 |
| Balanced | +0.53 / +0.124 | +0.38 / -0.015 | +0.48 / +0.056 | -0.72 / -0.012 | -0.60 / -0.138 | -0.64 / -0.075 |
| Aggressive | +0.63 / -0.045 | +3.44 / +0.560 | +2.17 / +0.251 | -0.62 / -0.203 | +2.46 / -0.206 | +1.06 / -0.222 |
| A → H | -0.05 / +0.001 | -0.09 / +0.000 | -0.08 / +0.000 | -0.06 / +0.000 | -0.11 / -0.002 | -0.08 / +0.000 |
| Y → C | +0.00 / +0.000 | +0.01 / +0.000 | +0.00 / +0.000 | +0.00 / +0.000 | +0.01 / +0.000 | +0.00 / +0.000 |
| shifted I → ' | +0.00 / +0.000 | -0.07 / +0.005 | -0.03 / +0.001 | +0.00 / +0.000 | -0.09 / +0.000 | -0.04 / +0.000 |
| R → L | +0.57 / +0.124 | +0.16 / +0.051 | +0.38 / +0.094 | -0.67 / -0.011 | -0.77 / -0.063 | -0.72 / -0.035 |
| H → R | +0.00 / -0.001 | +0.37 / -0.072 | +0.20 / -0.039 | +0.00 / -0.001 | +0.36 / -0.074 | +0.20 / -0.040 |
| L → H | +0.09 / -0.169 | +2.65 / +0.612 | +1.43 / +0.221 | +0.09 / -0.190 | +2.65 / -0.006 | +1.43 / -0.107 |
| G → S | +0.01 / +0.000 | +0.41 / -0.037 | +0.26 / -0.026 | +0.01 / -0.001 | +0.42 / -0.062 | +0.26 / -0.040 |
| accent-specific repeat | -0.27 / +0.000 | +0.00 / +0.000 | -0.16 / +0.000 | n/a | n/a | n/a |
| V/X/J → Alpha 2 | +0.00 / +0.000 | +0.01 / +0.000 | +0.01 / +0.000 | n/a | n/a | n/a |
| ' → V (not in the matrix) | +0.00 / +0.000 | -0.07 / +0.000 | -0.04 / +0.000 | n/a | n/a | n/a |

#### Utilization and literal repeat conflicts (per 100k symbols, case modelled)

*Pairs* is how often the rule's letter pair occurs in the text (counted on the text prefix the run types, so it can differ by a few from *uses*), the most the key could be used. *Uses* is how often the alt repeat key typed something other than a literal repeat with the rule on its own. *Doubles displaced* is how many doubled letters of the rule's first letter the alt repeat key could no longer type, out of all doubles of that letter.

| Rule | PT pairs | PT uses | PT doubles displaced | EN pairs | EN uses | EN doubles displaced |
|---|--:|--:|--:|--:|--:|--:|
| A → H | 11 | 11 | 4/4 | 20 | 20 | 5/5 |
| Y → C | 0 | 0 | 0/0 | 9 | 11 | 2/2 |
| shifted I → ' | 0 | 0 | - | 18 | 21 | - |
| R → L | 11 | 11 | 130/130 | 63 | 63 | 98/98 |
| H → R | 1 | 1 | 0/0 | 74 | 74 | 3/3 |
| L → H | 190 | 190 | 19/19 | 7 | 7 | 547/547 |
| G → S | 1 | 1 | 1/1 | 63 | 62 | 24/24 |
| accent-specific repeat | 28 | 28 | - | 0 | 0 | - |
| V/X/J → Alpha 2 | 128 | 0 | - | 0 | 0 | - |
| ' → V (not in the matrix) | 0 | 0 | - | 15 | 15 | - |

#### Doubled letters in the baseline (per 100k symbols)

| Corpus | Doubled letters | Most frequent |
|---|--:|--:|
| PT | 749 | ss 518, rr 130, ee 23, ll 19, oo 15, pp 11, tt 8, cc 7 |
| EN | 2110 | ll 547, ee 288, ss 262, oo 189, tt 143, ff 129, pp 121, rr 98 |

#### Accent-specific repeat and V/X/J → Alpha 2, on top of each candidate (case modelled; effort / SFB %)

| Variant | PT | EN | PT+EN |
|---|--:|--:|--:|
| conservative | -0.04 / +0.001 | -0.15 / +0.005 | -0.11 / +0.001 |
| conservative+ACCENT | -0.31 / +0.001 | -0.15 / +0.005 | -0.27 / +0.001 |
| conservative+VXJ | -0.04 / +0.001 | -0.14 / +0.005 | -0.10 / +0.001 |
| conservative+ACCENT+VXJ | -0.31 / +0.001 | -0.14 / +0.005 | -0.26 / +0.001 |
| balanced | +0.53 / +0.124 | +0.38 / -0.015 | +0.48 / +0.056 |
| balanced+ACCENT | +0.26 / +0.124 | +0.38 / -0.015 | +0.31 / +0.056 |
| balanced+VXJ | +0.53 / +0.124 | +0.39 / -0.015 | +0.49 / +0.056 |
| balanced+ACCENT+VXJ | +0.26 / +0.124 | +0.39 / -0.015 | +0.32 / +0.056 |
| aggressive | +0.63 / -0.045 | +3.44 / +0.560 | +2.17 / +0.251 |
| aggressive+ACCENT | +0.36 / -0.045 | +3.44 / +0.560 | +2.01 / +0.251 |
| aggressive+VXJ | +0.63 / -0.045 | +3.45 / +0.560 | +2.18 / +0.251 |
| aggressive+ACCENT+VXJ | +0.36 / -0.045 | +3.45 / +0.560 | +2.02 / +0.251 |

#### Thumb and finger load (PT+EN, case modelled)

| Layout (% of presses) | LP | LR | LM | LI | LT | RT | RI | RM | RR | RP |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Magic Romak (reference) | 4.2 | 7.2 | 11.0 | 10.0 | 16.8 | 6.5 | 10.5 | 16.3 | 12.0 | 5.5 |
| Caster, literal repeat only | 3.2 | 8.1 | 12.6 | 11.0 | 16.8 | 6.3 | 8.1 | 16.9 | 11.5 | 5.5 |
| Conservative | 3.2 | 8.1 | 12.6 | 11.0 | 16.9 | 6.3 | 8.1 | 16.9 | 11.5 | 5.5 |
| Balanced | 3.2 | 8.1 | 12.6 | 10.9 | 16.8 | 6.5 | 8.1 | 16.9 | 11.5 | 5.5 |
| Aggressive | 3.2 | 8.1 | 12.5 | 10.8 | 16.6 | 7.0 | 8.1 | 16.8 | 11.5 | 5.5 |

| Layout (PT+EN) | Alt repeat key presses /100k | Alpha 2 key presses /100k | Alpha 2 literal repeat presses /100k | Same-key repeats %, A2 repeat path | Same-key repeats %, tap twice path |
|---|--:|--:|--:|--:|--:|
| Caster, literal repeat only | 1399 | 5786 | 0 | 0.049 | 0.049 |
| Conservative | 1424 | 5762 | 1 | 0.044 | 0.045 |
| Balanced | 1381 | 5878 | 117 | 0.044 | 0.190 |
| Aggressive | 1221 | 6182 | 421 | 0.044 | 0.569 |

#### Case folded against case modelled (PT+EN; effort / SFB %)

| Variant | Case folded | Case modelled |
|---|--:|--:|
| conservative | -0.05 / +0.005 | -0.11 / +0.001 |
| balanced | +0.54 / +0.063 | +0.48 / +0.056 |
| aggressive | +2.22 / +0.262 | +2.17 / +0.251 |
| +I_APOS | +0.01 / +0.002 | -0.03 / +0.001 |

Shifted I → ' needs capitals to exist in the text, so it only moves in the case-modelled runs.

#### Sample size check: 100k against 500k symbols (PT+EN, case modelled; effort / SFB %)

| Variant | 100k symbols | 500k symbols |
|---|--:|--:|
| conservative | -0.11 / +0.001 | -0.10 / +0.003 |
| balanced | +0.48 / +0.056 | +0.42 / +0.047 |
| aggressive | +2.17 / +0.251 | +1.97 / +0.247 |
| +A_H | -0.08 / +0.000 | -0.06 / +0.002 |
| +Y_C | +0.00 / +0.000 | +0.01 / +0.000 |
| +I_APOS | -0.03 / +0.001 | -0.04 / +0.001 |
| +R_L | +0.38 / +0.094 | +0.34 / +0.080 |
| +H_R | +0.20 / -0.039 | +0.18 / -0.036 |
| +L_H | +1.43 / +0.221 | +1.35 / +0.218 |
| +G_S | +0.26 / -0.026 | +0.20 / -0.017 |
<!-- results:end -->

## Reading the results

- **The alt repeat key mostly is a literal repeat.** Per 100k symbols Portuguese has 749 doubled letters (`ss` 518, `rr` 130) and English
  2110 (`ll` 547, `ee` 288, `ss` 262); the alt repeat key presses are 1.4 per 100 symbols, and nearly all are doubles. A rule's real price is
  the doubles it displaces, and its benefit is limited to its few pairs (`ah`, `yc`, `rl`, `hr`, `lh`, `gs` each occur 0 to 190 times per 100k).
- **The rules avoid same-finger pairs, which effort does not price.** R, L and H* share the left index, Y and C the left pinky. A rule
  replaces such a pair with a thumb press, so effort rises slightly (the thumb costs more than the key it replaces) while SFB falls.
  That is why H → R and G → S read as "+0.2 effort, −0.03 SFB" and why they are left to the owner.
- **Literal repeat costs.** Through Alpha 2, a displaced double costs two thumb presses and a same-finger pair on R0 → R1: Balanced adds 117
  Alpha 2 literal repeats per 100k PT+EN symbols and Aggressive 421, which is where their SFB rise comes from. Tapping the key twice avoids
  that but raises the same-key repeat rate from 0.049% to 0.190% (Balanced) and 0.569% (Aggressive) of bigrams.
- **Thumb and finger load.** Conservative changes nothing measurable. Aggressive moves right-thumb load from 6.3% to 7.0% of presses
  (Alpha 2 and its repeat) and left-index load down 0.2 points.
- **Romak against Caster.** Not the question here, but the table shows it: in PT+EN Caster with a literal repeat is 8.1 effort worse than
  Magic Romak and 0.39 points better on SFB; in Portuguese it is 23.4 worse, in English 6.7 better. Rule choices move effort by tenths.

## Limitations of the model

- LayerBench types a letter with the alt repeat key whenever a rule applies and the press count ties, so *uses* are an upper bound on what a
  typist would do. Effort charges a thumb press more than a home-row key, so a rule that avoids an SFB shows as an effort cost.
- It does not model the typist choosing between tapping twice and Alpha 2's repeat; the two bounds above stand in for that choice.
- It never selects the V/X/J re-arm (the Alpha 2 key is taken first), so that rule's gain, if any, is invisible; same-key repeats are excluded
  from SFB and only show in the separate repeat rate.
- ZMK timings (adaptive-key prior idle 2000 ms, one-shot timeouts, tapping terms) are not modelled; neither is typing speed or rhythm.
- Magic Caster's Symbols, MEHS and letter chords are not in the model (the Caster Symbols and Numbers layers are Magic Romak's); the firmware has them since #48 (see [the chord report](magic-caster-chords.md)).
- Case: LayerBench writes a rule once per letter and does not model ZMK's separate shifted (`LS`) and caps (`RS`) trigger entries. The firmware
  has all three forms for each rule, the static test pins them, and the native tests exercise the shifted, caps-word and plain forms.
- The text is news prose in two languages; code, chat and names are not represented, and the sample is 100k symbols (the 500k check agrees).
- The screenshot's SFB (1.09%) is not reproduced (1.39%).

## Changing the rules

The Caster rules live in `zmk/features/adaptive.dtsi`, in the `#ifdef LAYOUT_CASTER` block of `alternate_repeat_key`. Adding R → L, for
example, is three `ADAPTIVE` lines there (lowercase, `LS(R)`, `RS(R)`), the expected table in `zmk/tests/test_alt_repeat.py`, and a native
scenario in `zmk/tests/native_keymap.py` followed by `--update` of the Caster snapshot only. `scripts/alt-repeat-benchmark/benchmark.test.ts`
already has the rule as `R_L`. Romak's snapshot, `keymap.snapshot.jsonl`, must not change.

## Verification

Commands run for this change and their outcomes are in the pull request. Not verified: a hardware build and typing test of the adopted
rules on a board, the 1.09% SFB of the reference screenshot, and the V/X/J → Alpha 2 and Y → C gains, which the model cannot see.
