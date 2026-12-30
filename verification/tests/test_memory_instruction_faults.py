"""Reject faulting memory instructions before architectural state changes."""
import copy

import pytest

from model.machine import Machine, MachineError
from tools.assembler.core import assemble_text


def snapshot(machine):
    return copy.deepcopy((machine.ctx, machine.mem, machine.last_ctx,
                          machine.stats, machine.trace, machine.user_csrs))


@pytest.mark.parametrize("op", ["LD R4,[R1]", "ST R4,[R1]",
                                "VLD V0,[R1]", "VST V0,[R1]",
                                "VLDS V0,[R1],R2", "VSTS V0,[R1],R2"])
def test_fault_does_not_commit(op):
    m = Machine(lanes=4, contexts=2, active_contexts=2, mem_words=8)
    m.load_program(assemble_text(op + "\nHALT\n").words)
    m.load_data(range(8))
    c = m.ctx[0]
    c.regs[1] = 8 if op.startswith(("LD ", "ST ")) else 6
    c.regs[2] = 2
    c.regs[4] = 99
    c.vregs[0] = [91, 92, 93, 94]
    before = snapshot(m)
    with pytest.raises(MachineError, match="out of range"):
        m.step()
    assert snapshot(m) == before


@pytest.mark.parametrize("op", ["VLD V0,[R1]", "VST V0,[R1]",
                                "VLDS V0,[R1],R2", "VSTS V0,[R1],R2"])
def test_inactive_out_of_bounds_lanes_do_not_fault(op):
    m = Machine(lanes=4, mem_words=8)
    m.load_program(assemble_text(op + "\nHALT\n").words)
    m.load_data(range(8))
    c = m.ctx[0]
    c.regs[1], c.regs[2] = 6, 1
    c.vregs[0] = [91, 92, 93, 94]
    c.mask = 0b0011
    assert m.step()
    assert c.pc == 1
    if op.startswith(("VLD ", "VLDS ")):
        assert c.vregs[0] == [6, 7, 93, 94]
    else:
        assert m.mem[6:] == [91, 92]


def test_wrapping_stride_and_r0_address_remain_valid():
    m = Machine(lanes=4, mem_words=8)
    m.load_program(assemble_text("VLDS V0,[R1],R2\nLD R4,[R0]\nHALT\n").words)
    m.load_data(range(8))
    c = m.ctx[0]
    c.regs[1], c.regs[2] = 3, 0xffffffff
    assert m.step()
    assert c.vregs[0] == [3, 2, 1, 0]
    c.regs[0] = 99  # Architecturally immutable zero, even if test setup edits it.
    assert m.step()
    assert c.regs[0] == c.regs[4] == 0
