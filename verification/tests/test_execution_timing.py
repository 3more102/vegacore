import pytest

from model.execution_timing import (
    DependencyScoreboardTiming,
    TimingInstruction,
    vector_memory_instruction,
)


def test_empty_program():
    r = DependencyScoreboardTiming().simulate([])
    assert r.instructions == 0
    assert r.total_cycles == 0
    assert r.ipc == 0.0


def test_independent_single_cycle_instructions_issue_back_to_back():
    p = [TimingInstruction("a", scalar_dst=(1,)), TimingInstruction("b", scalar_dst=(2,))]
    r = DependencyScoreboardTiming().simulate(p)
    assert [e.issue_cycle for e in r.events] == [0, 1]
    assert r.total_cycles == 2
    assert r.total_dependency_stalls == 0


def test_raw_dependency_waits_for_multicycle_writer():
    p = [TimingInstruction("mul", scalar_dst=(1,), latency=3), TimingInstruction("add", scalar_src=(1,), scalar_dst=(2,))]
    r = DependencyScoreboardTiming().simulate(p)
    assert [e.issue_cycle for e in r.events] == [0, 3]
    assert r.events[1].dependency_stall_cycles == 2


def test_waw_dependency_waits_for_older_writer():
    p = [TimingInstruction("old", scalar_dst=(3,), latency=4), TimingInstruction("new", scalar_dst=(3,), latency=1)]
    r = DependencyScoreboardTiming().simulate(p)
    assert r.events[1].issue_cycle == 4


def test_independent_vector_registers_do_not_stall():
    p = [TimingInstruction("vmul", vector_dst=(1,), latency=3), TimingInstruction("vadd", vector_src=(2,), vector_dst=(3,))]
    r = DependencyScoreboardTiming().simulate(p)
    assert r.events[1].issue_cycle == 1


def test_scalar_and_vector_namespaces_are_independent():
    p = [TimingInstruction("scalar", scalar_dst=(1,), latency=4), TimingInstruction("vector", vector_src=(1,), vector_dst=(2,))]
    r = DependencyScoreboardTiming().simulate(p)
    assert r.events[1].issue_cycle == 1


def test_conflict_free_vector_load_has_one_cycle_latency():
    p = [vector_memory_instruction("vld", base=0, lanes=8, stride=1, vector_dst=(1,))]
    r = DependencyScoreboardTiming(num_banks=8).simulate(p)
    assert r.events[0].latency == 1
    assert r.total_cycles == 1


def test_stride_eight_memory_conflict_produces_eight_cycle_latency():
    p = [vector_memory_instruction("vlds", base=0, lanes=8, stride=8, vector_dst=(1,))]
    r = DependencyScoreboardTiming(num_banks=8).simulate(p)
    assert r.events[0].latency == 8
    assert r.total_cycles == 8


def test_dependent_compute_waits_for_conflicted_load():
    p = [
        vector_memory_instruction("vlds", base=0, lanes=8, stride=8, vector_dst=(1,)),
        TimingInstruction("vadd", vector_src=(1,), vector_dst=(2,)),
    ]
    r = DependencyScoreboardTiming(num_banks=8).simulate(p)
    assert r.events[1].issue_cycle == 8
    assert r.events[1].dependency_stall_cycles == 7


def test_mask_reduces_memory_service_latency():
    p = [vector_memory_instruction("masked", base=0, lanes=8, stride=8, vl=8, mask=0x0F, vector_dst=(1,))]
    r = DependencyScoreboardTiming(num_banks=8).simulate(p)
    assert r.events[0].latency == 4


def test_reject_bad_register_index_and_latency():
    with pytest.raises(ValueError):
        DependencyScoreboardTiming().simulate([TimingInstruction("bad", scalar_src=(32,))])
    with pytest.raises(ValueError):
        DependencyScoreboardTiming().simulate([TimingInstruction("badlat", latency=0)])


def test_report_serialization():
    r = DependencyScoreboardTiming().simulate([TimingInstruction("op", scalar_dst=(1,), latency=2)])
    d = r.as_dict()
    assert d["instructions"] == 1
    assert d["events"][0]["completion_cycle"] == 2
