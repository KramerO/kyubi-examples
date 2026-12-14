"""Erzeugt die Pharma-Stammdaten des Beispielprojekts (WP-37.1, D-270/D-271).

Alle Namen sind **fiktiv** (aus Silben gebildet, keine realen Marken oder Wirkstoffe).
Die Länder sind echte ISO-3166-Codes und Ländernamen, sonst nichts Reales.
Gleicher Seed → gleiche Dateien. Nur Standardbibliothek.

Aufruf:  python3 examples/pharma/generate.py --out <ordner> [--seed 37]
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

SEED_DEFAULT = 37
DUPLICATE_RATE = 0.03  # Schreibweisenvarianten für Stammdaten-Übungen

LAENDER: list[tuple[str, str, str]] = [  # (code, name, region)
    ("DE", "Deutschland", "DACH"), ("AT", "Österreich", "DACH"), ("CH", "Schweiz", "DACH"),
    ("FR", "Frankreich", "Westeuropa"), ("BE", "Belgien", "Westeuropa"), ("NL", "Niederlande", "Westeuropa"),
    ("ES", "Spanien", "Südeuropa"), ("IT", "Italien", "Südeuropa"), ("PT", "Portugal", "Südeuropa"),
    ("GB", "Vereinigtes Königreich", "Nordeuropa"), ("IE", "Irland", "Nordeuropa"),
    ("SE", "Schweden", "Nordeuropa"), ("DK", "Dänemark", "Nordeuropa"), ("NO", "Norwegen", "Nordeuropa"),
    ("FI", "Finnland", "Nordeuropa"), ("PL", "Polen", "Osteuropa"), ("CZ", "Tschechien", "Osteuropa"),
    ("HU", "Ungarn", "Osteuropa"), ("RO", "Rumänien", "Osteuropa"), ("US", "USA", "Nordamerika"),
    ("CA", "Kanada", "Nordamerika"), ("MX", "Mexiko", "Lateinamerika"), ("BR", "Brasilien", "Lateinamerika"),
    ("AR", "Argentinien", "Lateinamerika"), ("CL", "Chile", "Lateinamerika"),
    ("JP", "Japan", "Asien-Pazifik"), ("KR", "Südkorea", "Asien-Pazifik"), ("CN", "China", "Asien-Pazifik"),
    ("IN", "Indien", "Asien-Pazifik"), ("AU", "Australien", "Asien-Pazifik"), ("NZ", "Neuseeland", "Asien-Pazifik"),
    ("SG", "Singapur", "Asien-Pazifik"), ("TH", "Thailand", "Asien-Pazifik"), ("ZA", "Südafrika", "Afrika"),
    ("EG", "Ägypten", "Afrika"), ("NG", "Nigeria", "Afrika"), ("KE", "Kenia", "Afrika"),
]
REGIONEN = sorted({region for _, _, region in LAENDER})  # 12 Regionen, siehe Test

SILBEN_A = ["ka", "lu", "mer", "vi", "tor", "sen", "bra", "dol", "fen", "gil", "hal", "ixo", "jen", "kor", "lum", "nev"]
SILBEN_B = ["ta", "ri", "min", "zo", "pra", "lex", "dor", "vin", "sta", "bel", "qua", "ron", "tur", "fa", "mo", "xe"]
ENDUNGEN_WIRKSTOFF = ["ol", "mab", "pril", "azin", "tide", "vir", "statin", "oxin"]
ENDUNGEN_HERSTELLER = ["Pharm", "Medic", "Vita", "Lab", "Thera", "Bio"]
DARREICHUNG = ["Tablette", "Kapsel", "Lösung", "Injektion", "Salbe", "Pulver"]
PACKUNG_GROESSEN = [10, 20, 30, 50, 100]


def _name(rng: random.Random, parts: list[str]) -> str:
    return rng.choice(SILBEN_A).capitalize() + rng.choice(SILBEN_B) + rng.choice(parts)


def wirkstoffe(rng: random.Random, n: int) -> list[dict[str, str]]:
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    while len(out) < n:
        name = _name(rng, ENDUNGEN_WIRKSTOFF)
        if name in seen:
            continue
        seen.add(name)
        out.append({"wirkstoff_id": f"W{len(out) + 1:04d}", "name": name,
                    "klasse": rng.choice(["Antibiotikum", "Antihypertonikum", "Analgetikum", "Antidiabetikum", "Onkologikum"])})
    return out


def hersteller(rng: random.Random, n: int) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for i in range(n):
        name = rng.choice(SILBEN_A).capitalize() + rng.choice(SILBEN_B) + " " + rng.choice(ENDUNGEN_HERSTELLER)
        rows.append({"hersteller_id": f"H{i + 1:04d}", "name": name,
                     "sitz_land": rng.choice(LAENDER)[0]})
    duplicates = [dict(r, hersteller_id=f"H{len(rows) + k + 1:04d}", name=r["name"].upper())
                  for k, r in enumerate(rng.sample(rows, round(n * DUPLICATE_RATE)))]
    return rows + duplicates


def produkte(rng: random.Random, n: int, wirk: list[dict[str, str]], herst: list[dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for i in range(n):
        rows.append({"produkt_id": f"P{i + 1:05d}", "handelsname": _name(rng, ["x", "ex", "ol", "zin"]),
                     "wirkstoff_id": rng.choice(wirk)["wirkstoff_id"],
                     "hersteller_id": rng.choice(herst)["hersteller_id"],
                     "darreichung": rng.choice(DARREICHUNG)})
    return rows


def packungen(rng: random.Random, prods: list[dict[str, str]], n: int) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for i in range(n):
        prod = rng.choice(prods)
        rows.append({"packung_id": f"K{i + 1:06d}", "produkt_id": prod["produkt_id"],
                     "groesse": str(rng.choice(PACKUNG_GROESSEN)), "einheit": "Stück"})
    return rows


def laender() -> list[dict[str, str]]:
    return [{"land_code": c, "name": name, "region": region} for c, name, region in LAENDER]


def regionen() -> list[dict[str, str]]:
    return [{"region": r} for r in REGIONEN]


def generate(out: Path, seed: int = SEED_DEFAULT) -> dict[str, int]:
    rng = random.Random(seed)
    wirk = wirkstoffe(rng, 200)
    herst = hersteller(rng, 150)
    prods = produkte(rng, 800, wirk, herst)
    pack = packungen(rng, prods, 2000)
    tables = {
        "laender": laender(), "regionen": regionen(), "wirkstoffe": wirk,
        "hersteller": herst, "produkte": prods, "packungen": pack,
    }
    out.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for name, rows in tables.items():
        with (out / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        counts[name] = len(rows)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=SEED_DEFAULT)
    args = parser.parse_args()
    for name, count in generate(args.out, args.seed).items():
        print(f"{name}: {count}")


if __name__ == "__main__":
    main()
