# Magic Caster letter chords: overlap with ordinary typing

Issue [#48 (MC-05)](https://github.com/rafaelromao/keyboards/issues/48). **Status: report only. No timing and no chord position was changed.**

The eight letter chords are approved and in the firmware (`zmk/definitions/layouts/caster.dtsi`; the masks, layers and
`COMBO_TERM` of 30 ms are shared with Magic Romak):

| Keys | Types | Hold (existing mod-taps) |
|---|---|---|
| D + L | x | none |
| T + R | j | Shift+Alt |
| M + H* | v | none |
| P + O | q | none |
| N + E | k | Shift+Alt |
| B + , | z | none |
| S + T | w | Ctrl+Alt |
| E + A | y | Ctrl+Alt |

A chord fires when its two keys go down within 30 ms, so a fast roll over the same two keys can type the chord's letter instead of
the two letters. The tables below count how often each key pair is an adjacent pair in text, in both orders, per 100,000 letters. They
measure the text, not anybody's typing speed: how many of those pairs are rolled inside 30 ms is a question for the owner's own
timings, which this report does not have.

## Frequencies

<!-- chord-frequency:begin -->
| Chord | Keys | PT forward | PT backward | EN forward | EN backward | PT rank | EN rank |
|---|---|---:|---:|---:|---:|---:|---:|
| caster x | d+l | 0.8 | 19.7 | 27.1 | 206.0 | 294 | 116 |
| caster j | t+r | 565.3 | 284.6 | 312.3 | 321.1 | 46 | 75 |
| caster v | m+h | 0.0 | 1.3 | 0.8 | 7.2 | 605 | 357 |
| caster q | p+o | 634.2 | 96.8 | 285.8 | 193.5 | 39 | 88 |
| caster k | n+e | 240.6 | 1265.4 | 572.1 | 1063.4 | 7 | 9 |
| caster z | b+, | 2.1 | 0.0 | 2.4 | 0.0 | - | - |
| caster w | s+t | 852.8 | 9.4 | 911.2 | 296.5 | 23 | 16 |
| caster y | e+a | 104.7 | 18.5 | 643.7 | 16.0 | 158 | 30 |
| romak k | m+g | 2.7 | 3.1 | 0.6 | 4.7 | 494 | 379 |
| romak w | s+t | 852.8 | 9.4 | 911.2 | 296.5 | 23 | 16 |
| romak v | c+p | 2.3 | 3.9 | 1.5 | 6.2 | 457 | 364 |
| romak q | n+s | 263.5 | 2.3 | 357.6 | 21.7 | 88 | 61 |
| romak x | l+o | 305.5 | 293.5 | 308.2 | 290.7 | 77 | 79 |
| romak z | r+a | 1542.6 | 1270.2 | 508.2 | 948.8 | 3 | 15 |
| romak j | h+, | 5.1 | 0.0 | 22.3 | 0.0 | - | - |
| romak y | a+e | 18.5 | 104.7 | 16.0 | 643.7 | 158 | 30 |

Both orders of all eight pairs per 100,000 letters, PT/EN: caster 4096/4859; romak 4680/4338.

| Home-row triple | Keys | PT | EN |
|---|---|---:|---:|
| caster left | s+t+r | 122.8 | 171.0 |
| caster right | n+e+a | 99.3 | 81.4 |
| romak left | n+s+t | 47.9 | 126.3 |
| romak right | r+a+e | 310.0 | 622.8 |
<!-- chord-frequency:end -->

Reproduce with `scripts/chord-frequency/report.py --corpora <layerbench>/apps/web/public/corpora` (LayerBench at the commit pinned in
`scripts/alt-repeat-benchmark/run.sh`; the Leipzig news 2023 samples `pt-br-general` and `en-general`, hashes in `results.json`).
*Forward* is the order written in the Keys column, *rank* is the rank of the more frequent order among all adjacent letter pairs. `b+,`
is a word ending in b before a comma, and h+, likewise. A test keeps the pairs equal to the firmware and this table equal to `results.json`.

## Findings

- **The three the issue names are real overlaps.** `T+R` (j) is `tr` in 565 PT and 312 EN places per 100k letters (and `rt`
  285 and 321). `P+O` (q) is `po` in 634 PT and 286 EN (and `op`, 97 and 194). `N+E` (k) is the worst: `ne` 241 and 572, and the very common
  `en` 1,265 and 1,063 (ranks 7 and 9), an inward roll on the right hand.
- **`S+T` (w) and `E+A` (y) are not new.** `S+T` is the same two keys as Magic Romak's `w` (`st` 853 and 911). `E+A` is on the same
  physical keys as Romak's `y` (Romak types `ae` there, Caster `ea`: 105 and 644 for `ea`, English being the one to watch).
- **Magic Caster is not worse overall.** The eight pairs add up to 4,096 (PT) and 4,859 (EN) per 100k letters against Magic Romak's 4,680 and
  4,338. Romak's `r+a` chord is as exposed as Caster's worst, `n+e`: 2,813 PT and 1,457 EN in both orders against 1,506 and 1,635.
- **`D+L` (x), `M+H*` (v) and `B+,` (z) are almost free:** `dl` and `mh` are rare in both languages and `b,` is a word end.
- **Three-key overlaps.** Each two-key chord is a subset of a three-key combo on the same hand (Meh+Space `S T R`, Meh+Enter `N E A`,
  Hyper+Space and Hyper+Enter on the bottom row). A three-key press still resolves to the three-key combo: the native test "mehs typing copy
  survives Enter" presses `E+A+R0` within 10 ms and gets Enter, not `y`. The home-row triples are rarer than their pairs: `str` in any order 123 and 171, `nea` 99 and 81 per 100k (Romak's `rae` is 310 and 623).

## Recommendation (proposals; none is applied)

1. **Keep the timings.** Nothing here shows that 30 ms is wrong, only which pairs would show it. The first thing to find out is how many
   `tr`, `po` and `ne`/`en` rolls the owner types under 30 ms; that needs keystroke timestamps, not a corpus.
2. **If `tr`, `po` or `ne` misfire, shorten only those three.** A per-combo `timeout-ms` of about 20 ms on `cb_w` (T+R), `cb_x` (P+O) and
   `cb_z` (N+E) is the smallest change. It needs a `COMBO` variant that takes the timeout; the shared macro uses `COMBO_TERM`.
3. **Do not use `require-prior-idle-ms` on the letter chords.** These chords are typed in the middle of words, so a prior-idle requirement would
   stop them from firing at all (the Vim-mode chord uses it because it is typed alone).
4. **Do not move chords.** Relocating `j`, `q` or `k` would break the approved positions and the QMK port (MC-06) for a problem not yet measured.
