#!/usr/bin/env python3
"""How often the Magic Caster letter chords overlap ordinary typing (MC-05, #48).

A chord fires when its two keys go down within COMBO_TERM (30 ms), so a fast roll
over the same two keys can type the chord's letter instead of the two letters
typed. This script counts how often each chord's key pair is an adjacent pair in
Portuguese and English text, in both orders, and compares them with Magic Romak's.
It measures the text, not anybody's typing speed: how many of those pairs are
actually rolled inside 30 ms is for the owner's own timings to say.

    report.py --corpora <layerbench>/apps/web/public/corpora   # recompute results.json
    report.py                                                  # print the table of the page

The corpora are the Leipzig news 2023 samples (30k sentences each) that LayerBench
ships, at the commit pinned by scripts/alt-repeat-benchmark/run.sh.
"""

import argparse
import collections
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
CORPORA = {"pt": "pt-br-general", "en": "en-general"}
# The key pair of every chord, by the letter the chord types: the two physical keys' letters
# (H* is typed as h and the comma key as ','). Magic Caster is pinned to the firmware by
# zmk/tests/test_chord_frequency.py; Magic Romak's pairs are the same masks on its letters.
LAYOUTS = {
    "caster": {"x": "dl", "j": "tr", "v": "mh", "q": "po", "k": "ne", "z": "b,", "w": "st", "y": "ea"},
    "romak": {"k": "mg", "w": "st", "v": "cp", "q": "ns", "x": "lo", "z": "ra", "j": "h,", "y": "ae"},
}
# The home-row triples that are also three-key combos (Meh+Space and Meh+Enter on
# LHR LHM LHI and RHI RHM RHR): the chords of their neighbours are subsets of them.
TRIPLES = {
    "caster": {"left": "str", "right": "nea"},
    "romak": {"left": "nst", "right": "rae"},
}


def pairs(path):
    """Adjacent letter pairs and triples: ({pair: count}, {triple: count}), and the letter total."""
    text = path.read_text(encoding="utf8").lower()
    text = "".join(c if c.isalpha() or c == "," else " " for c in text)
    counts = collections.Counter(a + b for a, b in zip(text, text[1:]) if a != " " and b != " ")
    triples = collections.Counter(text[i:i + 3] for i in range(len(text) - 2) if " " not in text[i:i + 3])
    return counts, triples, sum(1 for c in text if c.isalpha())


def measure(corpora):
    out = {"corpora": {}, "layouts": {name: {} for name in LAYOUTS}, "triples": {name: {} for name in TRIPLES}}
    for key, corpus in CORPORA.items():
        sample = Path(corpora) / corpus / "sample.txt"
        counts, triples, letters = pairs(sample)
        out["corpora"][key] = {"id": corpus, "letters": letters, "sha256": hashlib.sha256(sample.read_bytes()).hexdigest()}
        ranked = [pair for pair, _ in counts.most_common() if "," not in pair]
        for layout, chords in LAYOUTS.items():
            for letter, pair in chords.items():
                forward, backward = counts[pair], counts[pair[::-1]]
                best = max(pair, pair[::-1], key=counts.__getitem__)
                out["layouts"][layout].setdefault(letter, {"pair": pair})[key] = {
                    "forward": round(forward * 100000 / letters, 1),
                    "backward": round(backward * 100000 / letters, 1),
                    "rank": ranked.index(best) + 1 if best in ranked else None,
                }
        for layout, sets in TRIPLES.items():
            for side, letters3 in sets.items():
                total = sum(triples[("".join(order))] for order in itertools.permutations(letters3))
                out["triples"][layout].setdefault(side, {"letters": letters3})[key] = round(total * 100000 / letters, 1)
    return out


def table(results):
    lines = [
        "| Chord | Keys | PT forward | PT backward | EN forward | EN backward | PT rank | EN rank |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for layout in ("caster", "romak"):
        for letter, row in results["layouts"][layout].items():
            pt, en = row["pt"], row["en"]
            rank = lambda r: "-" if r["rank"] is None else str(r["rank"])
            lines.append(
                f"| {layout} {letter} | {row['pair'][0]}+{row['pair'][1]} | {pt['forward']:.1f} | {pt['backward']:.1f} | "
                f"{en['forward']:.1f} | {en['backward']:.1f} | {rank(pt)} | {rank(en)} |"
            )
    totals = {
        layout: {
            key: round(sum(row[key]["forward"] + row[key]["backward"] for row in rows.values()), 1)
            for key in CORPORA
        }
        for layout, rows in results["layouts"].items()
    }
    lines.append("")
    lines.append("Both orders of all eight pairs per 100,000 letters, PT/EN: " + "; ".join(
        f"{layout} {totals[layout]['pt']:.0f}/{totals[layout]['en']:.0f}" for layout in LAYOUTS
    ) + ".")
    lines.append("")
    lines.append("| Home-row triple | Keys | PT | EN |")
    lines.append("|---|---|---:|---:|")
    for layout, sides in results["triples"].items():
        for side, row in sides.items():
            lines.append(f"| {layout} {side} | {'+'.join(row['letters'])} | {row['pt']:.1f} | {row['en']:.1f} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpora", help="LayerBench apps/web/public/corpora: recompute results.json")
    args = parser.parse_args()
    if args.corpora:
        RESULTS.write_text(json.dumps(measure(args.corpora), indent=2, ensure_ascii=False) + "\n")
        print(f"Wrote {RESULTS}")
    print(table(json.loads(RESULTS.read_text())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
