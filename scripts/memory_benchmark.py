#!/usr/bin/env python3
"""Generate deterministic bank-conflict timing reports for vector memory."""
from __future__ import annotations
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from model.memory_timing import BankedScratchpadTiming

OUT = ROOT / "results" / "benchmarks"
OUT.mkdir(parents=True, exist_ok=True)

rows = []
for banks in (4, 8, 16):
    model = BankedScratchpadTiming(banks)
    for stride in (1, 2, 4, 8):
        r = model.analyze_vector(base=0, lanes=8, stride=stride)
        rows.append({
            "banks": banks,
            "lanes": 8,
            "stride_words": stride,
            "active_lanes": r.active_lanes,
            "service_cycles": r.service_cycles,
            "serialization_stall_cycles": r.serialization_stall_cycles,
            "conflict_excess_accesses": r.conflict_excess_accesses,
            "accesses_per_cycle": round(r.accesses_per_cycle, 6),
            "bank_slot_efficiency": round(r.bank_slot_efficiency, 6),
        })

csv_path = OUT / "memory_bank_results.csv"
json_path = OUT / "memory_bank_results.json"
md_path = OUT / "memory_bank_results.md"
with csv_path.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
json_path.write_text(json.dumps(rows, indent=2) + "\n")

md = [
    "# VegaCore banked-scratchpad timing study",
    "",
    "> **Measurement level:** deterministic analytical timing model. This is not measured RTL/FPGA/ASIC performance.",
    "",
    "The model assumes each memory bank can service at most one 32-bit word access per cycle. Vector lanes targeting the same bank serialize in lane order.",
    "",
    "| Banks | Lanes | Stride (words) | Service cycles | Stall cycles | Excess conflicts | Accesses/cycle | Bank-slot efficiency |",
    "|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for r in rows:
    md.append(
        f"| {r['banks']} | {r['lanes']} | {r['stride_words']} | {r['service_cycles']} | "
        f"{r['serialization_stall_cycles']} | {r['conflict_excess_accesses']} | "
        f"{r['accesses_per_cycle']:.3f} | {r['bank_slot_efficiency']:.1%} |"
    )
md += [
    "",
    "For the default 8-lane/8-bank study, unit-stride traffic is conflict-free, while a stride of 8 words maps every lane to the same bank and therefore requires eight service cycles.",
    "",
]
md_path.write_text("\n".join(md))
print(md_path.read_text())
