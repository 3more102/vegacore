from tools.assembler.core import assemble_text
from model.machine import Machine


def run(text,**kw):
    m=Machine(**kw)
    m.load_program(assemble_text(text).words)
    return m.run()


def test_read_only_counters_are_sampled_before_current_issue():
    m=run("""CSRREAD R1,0
CSRREAD R2,1
CSRREAD R3,3
CSRREAD R4,6
HALT""")
    assert m.ctx[0].regs[1:5]==[0,1,2,3]
    assert m.stats["cycles"]==m.stats["retired"]==m.stats["scheduler_issues"]==5
    assert m.stats["scalar_insts"]==5


def test_prefixed_vector_memory_branch_and_user_counter_reads():
    m=run("""MOVI R1,5
VBROADCAST V0,R1
VADD V1,V0,V0
ST R1,[R0]
LD R2,[R0]
BEQ R0,R0,next
next: CSRWRITE 8,R1
CSRREAD R3,0
CSRREAD R4,1
CSRREAD R5,2
CSRREAD R6,3
CSRREAD R7,4
CSRREAD R8,5
CSRREAD R9,6
CSRREAD R10,7
CSRREAD R11,8
CSRREAD R12,16
HALT""",lanes=8)
    assert m.ctx[0].regs[3:13]==[7,8,2,8,1,2,13,16,5,0]
    assert m.mem[0]==5
    assert m.stats["cycles"]==18


def test_interleaved_contexts_read_shared_previous_counts_and_r0_unchanged():
    m=run("""CSRREAD R1,0
CSRREAD R0,0
CSRREAD R2,1
HALT""",contexts=2,active_contexts=2)
    assert [c.regs[1] for c in m.ctx]==[0,1]
    assert [c.regs[2] for c in m.ctx]==[4,5]
    assert all(c.regs[0]==0 for c in m.ctx)
    assert m.stats["retired"]==8
