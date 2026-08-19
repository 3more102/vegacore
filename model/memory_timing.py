"""Bank-conflict timing model for VegaCore vector scratchpad research.

This module does not change the architectural ISA model.  It estimates the
number of service cycles required by a vector memory access when a scratchpad
can accept at most one word per bank per cycle.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True)
class MemoryAccessReport:
    num_banks: int
    addresses: tuple[int, ...]
    active: tuple[bool, ...]
    bank_counts: tuple[int, ...]
    active_lanes: int
    service_cycles: int
    conflict_excess_accesses: int
    serialization_stall_cycles: int
    accesses_per_cycle: float
    bank_slot_efficiency: float

    def as_dict(self) -> dict[str, object]:
        return {
            "num_banks": self.num_banks,
            "addresses": list(self.addresses),
            "active": list(self.active),
            "bank_counts": list(self.bank_counts),
            "active_lanes": self.active_lanes,
            "service_cycles": self.service_cycles,
            "conflict_excess_accesses": self.conflict_excess_accesses,
            "serialization_stall_cycles": self.serialization_stall_cycles,
            "accesses_per_cycle": self.accesses_per_cycle,
            "bank_slot_efficiency": self.bank_slot_efficiency,
        }


class BankedScratchpadTiming:
    """Estimate vector scratchpad service time for one-access-per-bank memory."""

    def __init__(self, num_banks: int = 8):
        if num_banks < 1:
            raise ValueError("num_banks must be >= 1")
        self.num_banks = int(num_banks)

    def analyze(self, addresses: Sequence[int], active: Iterable[bool] | None = None) -> MemoryAccessReport:
        addrs = tuple(int(a) for a in addresses)
        if any(a < 0 for a in addrs):
            raise ValueError("addresses must be non-negative word addresses")
        if active is None:
            act = tuple(True for _ in addrs)
        else:
            act = tuple(bool(x) for x in active)
            if len(act) != len(addrs):
                raise ValueError("active mask length must match addresses")

        counts = [0] * self.num_banks
        for addr, enabled in zip(addrs, act):
            if enabled:
                counts[addr % self.num_banks] += 1

        active_lanes = sum(act)
        nonempty_banks = sum(1 for x in counts if x)
        service_cycles = max(counts, default=0)
        excess = active_lanes - nonempty_banks
        stalls = max(0, service_cycles - 1) if active_lanes else 0
        apc = active_lanes / service_cycles if service_cycles else 0.0
        efficiency = active_lanes / (service_cycles * self.num_banks) if service_cycles else 0.0

        return MemoryAccessReport(
            num_banks=self.num_banks,
            addresses=addrs,
            active=act,
            bank_counts=tuple(counts),
            active_lanes=active_lanes,
            service_cycles=service_cycles,
            conflict_excess_accesses=excess,
            serialization_stall_cycles=stalls,
            accesses_per_cycle=apc,
            bank_slot_efficiency=efficiency,
        )

    def analyze_vector(self, base: int, lanes: int, stride: int = 1, *, vl: int | None = None, mask: int | None = None) -> MemoryAccessReport:
        if lanes < 0:
            raise ValueError("lanes must be >= 0")
        if base < 0 or stride < 0:
            raise ValueError("base and stride must be non-negative word-address values")
        if vl is None:
            vl = lanes
        if not 0 <= vl <= lanes:
            raise ValueError("vl must be in range 0..lanes")
        if mask is None:
            mask = (1 << lanes) - 1 if lanes else 0
        addresses = [base + i * stride for i in range(lanes)]
        active = [i < vl and bool((mask >> i) & 1) for i in range(lanes)]
        return self.analyze(addresses, active)
