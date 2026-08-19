import pytest
from model.memory_timing import BankedScratchpadTiming


def test_reject_zero_banks():
    with pytest.raises(ValueError):
        BankedScratchpadTiming(0)


def test_conflict_free_unit_stride_8x8():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 1)
    assert r.service_cycles == 1
    assert r.conflict_excess_accesses == 0
    assert r.accesses_per_cycle == 8
    assert r.bank_slot_efficiency == 1.0


def test_stride_two_uses_two_cycles():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 2)
    assert r.bank_counts == (2, 0, 2, 0, 2, 0, 2, 0)
    assert r.service_cycles == 2
    assert r.serialization_stall_cycles == 1


def test_stride_four_uses_four_cycles():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 4)
    assert r.service_cycles == 4
    assert r.conflict_excess_accesses == 6


def test_stride_eight_all_alias_one_bank():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 8)
    assert r.bank_counts[0] == 8
    assert sum(r.bank_counts[1:]) == 0
    assert r.service_cycles == 8
    assert r.serialization_stall_cycles == 7


def test_four_banks_unit_stride_needs_two_cycles():
    r = BankedScratchpadTiming(4).analyze_vector(0, 8, 1)
    assert r.service_cycles == 2
    assert r.bank_counts == (2, 2, 2, 2)


def test_sixteen_banks_unit_stride_is_one_cycle():
    r = BankedScratchpadTiming(16).analyze_vector(32, 8, 1)
    assert r.service_cycles == 1
    assert r.active_lanes == 8


def test_vl_limits_active_lanes():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 8, vl=4)
    assert r.active_lanes == 4
    assert r.service_cycles == 4


def test_mask_limits_active_lanes():
    r = BankedScratchpadTiming(8).analyze_vector(0, 8, 1, mask=0x55)
    assert r.active_lanes == 4
    assert r.service_cycles == 1


def test_reject_negative_address():
    with pytest.raises(ValueError):
        BankedScratchpadTiming(8).analyze([0, -1])


def test_report_serializes_to_dict():
    d = BankedScratchpadTiming(8).analyze_vector(4, 4, 1).as_dict()
    assert d["num_banks"] == 8
    assert d["addresses"] == [4, 5, 6, 7]
    assert d["service_cycles"] == 1
