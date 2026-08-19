"""Latency-aware in-order issue/scoreboard timing model for VegaCore research.

This model is deliberately microarchitectural rather than architectural: it does
not change ISA results.  It estimates issue/completion timing when instructions
can take multiple cycles and dependent instructions wait for register readiness.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, Sequence

from model.memory_timing import BankedScratchpadTiming


@dataclass(frozen=True)
class TimingInstruction:
    name: str
    scalar_src: tuple[int, ...] = ()
    scalar_dst: tuple[int, ...] = ()
    vector_src: tuple[int, ...] = ()
    vector_dst: tuple[int, ...] = ()
    latency: int = 1
    memory_addresses: tuple[int, ...] = ()
    memory_active: tuple[bool, ...] = ()

    def effective_latency(self, memory: BankedScratchpadTiming | None = None) -> int:
        if self.latency < 1:
            raise ValueError("instruction latency must be >= 1")
        if not self.memory_addresses:
            return self.latency
        if memory is None:
            raise ValueError("memory timing model required for memory instruction")
        active = self.memory_active if self.memory_active else None
        return max(self.latency, memory.analyze(self.memory_addresses, active).service_cycles)


@dataclass(frozen=True)
class TimingEvent:
    index: int
    name: str
    issue_cycle: int
    completion_cycle: int
    latency: int
    dependency_stall_cycles: int

    def as_dict(self) -> dict[str, int | str]:
        return {
            "index": self.index,
            "name": self.name,
            "issue_cycle": self.issue_cycle,
            "completion_cycle": self.completion_cycle,
            "latency": self.latency,
            "dependency_stall_cycles": self.dependency_stall_cycles,
        }


@dataclass(frozen=True)
class TimingReport:
    events: tuple[TimingEvent, ...]
    total_cycles: int
    total_dependency_stalls: int
    instructions: int
    ipc: float

    def as_dict(self) -> dict[str, object]:
        return {
            "instructions": self.instructions,
            "total_cycles": self.total_cycles,
            "total_dependency_stalls": self.total_dependency_stalls,
            "ipc": self.ipc,
            "events": [e.as_dict() for e in self.events],
        }


class DependencyScoreboardTiming:
    """Deterministic in-order single-issue timing model with RAW/WAW interlocks."""

    def __init__(self, scalar_regs: int = 32, vector_regs: int = 16, *, num_banks: int = 8):
        if scalar_regs < 1 or vector_regs < 1:
            raise ValueError("register counts must be >= 1")
        self.scalar_regs = int(scalar_regs)
        self.vector_regs = int(vector_regs)
        self.memory = BankedScratchpadTiming(num_banks)

    def _check_regs(self, regs: Iterable[int], limit: int, kind: str) -> tuple[int, ...]:
        out = tuple(int(r) for r in regs)
        for r in out:
            if not 0 <= r < limit:
                raise ValueError(f"{kind} register index out of range: {r}")
        return out

    def simulate(self, program: Sequence[TimingInstruction]) -> TimingReport:
        scalar_ready = [0] * self.scalar_regs
        vector_ready = [0] * self.vector_regs
        next_issue = 0
        events: list[TimingEvent] = []

        for index, inst in enumerate(program):
            ssrc = self._check_regs(inst.scalar_src, self.scalar_regs, "scalar")
            sdst = self._check_regs(inst.scalar_dst, self.scalar_regs, "scalar")
            vsrc = self._check_regs(inst.vector_src, self.vector_regs, "vector")
            vdst = self._check_regs(inst.vector_dst, self.vector_regs, "vector")
            latency = inst.effective_latency(self.memory)

            dependency_ready = 0
            for r in ssrc:
                dependency_ready = max(dependency_ready, scalar_ready[r])
            for r in vsrc:
                dependency_ready = max(dependency_ready, vector_ready[r])
            # WAW protection: do not issue a new writer before the older writer retires.
            for r in sdst:
                if r != 0:
                    dependency_ready = max(dependency_ready, scalar_ready[r])
            for r in vdst:
                dependency_ready = max(dependency_ready, vector_ready[r])

            issue = max(next_issue, dependency_ready)
            stalls = issue - next_issue
            completion = issue + latency

            for r in sdst:
                if r != 0:  # scalar R0 remains architecturally immutable
                    scalar_ready[r] = completion
            for r in vdst:
                vector_ready[r] = completion

            events.append(TimingEvent(index, inst.name, issue, completion, latency, stalls))
            next_issue = issue + 1

        total_cycles = max((e.completion_cycle for e in events), default=0)
        total_stalls = sum(e.dependency_stall_cycles for e in events)
        instructions = len(events)
        ipc = instructions / total_cycles if total_cycles else 0.0
        return TimingReport(tuple(events), total_cycles, total_stalls, instructions, ipc)


def vector_memory_instruction(
    name: str,
    *,
    base: int,
    lanes: int,
    stride: int = 1,
    vl: int | None = None,
    mask: int | None = None,
    vector_dst: Sequence[int] = (),
    vector_src: Sequence[int] = (),
) -> TimingInstruction:
    if lanes < 0 or base < 0 or stride < 0:
        raise ValueError("base, lanes and stride must be non-negative")
    if vl is None:
        vl = lanes
    if not 0 <= vl <= lanes:
        raise ValueError("vl must be in range 0..lanes")
    if mask is None:
        mask = (1 << lanes) - 1 if lanes else 0
    addresses = tuple(base + i * stride for i in range(lanes))
    active = tuple(i < vl and bool((mask >> i) & 1) for i in range(lanes))
    return TimingInstruction(
        name=name,
        vector_src=tuple(vector_src),
        vector_dst=tuple(vector_dst),
        latency=1,
        memory_addresses=addresses,
        memory_active=active,
    )
