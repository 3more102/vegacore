import pytest
from tools.assembler.core import assemble_text, AssemblyError
from model.machine import Machine

@pytest.mark.parametrize("instruction",[
    "MOVI R1,1,",
    "ADD R1,R2,R3,",
    "CLR R1,",
    "MOVI ,R1,1",
    "MOVI R1,,1",
    "LD R1,[R0",
    "LD R1,[R0]]",
    "ST R1,[[R0]]",
    ".equ SIZE,4,",
    "MOVI R1,1, # ignored comment",
])
def test_malformed_delimiter_is_contextual_assembly_error(instruction):
    with pytest.raises(AssemblyError,match=r"sample.s:2:") as exc:
        assemble_text("NOP\n"+instruction+"\nHALT",filename="sample.s")
    assert any(word in str(exc.value) for word in ("operand","bracket"))


def test_valid_delimiters_comments_memory_and_pseudo_operations():
    program=assemble_text("""# valid syntax
.equ OFFSET, 2
LI R1, 5
ST R1, [R0 + OFFSET] ; comment
LD R2, [R0 + OFFSET]
CLR R3
HALT
""")
    m=Machine();m.load_program(program.words);m.run()
    assert m.ctx[0].regs[1:4]==[5,5,0]
    assert m.mem[2]==5


def test_no_operands_and_whitespace_are_valid():
    result=assemble_text("NOP  \nHALT # no operands\n")
    assert len(result.words)==2

def test_cli_never_writes_image_for_malformed_operand_list(tmp_path):
    from pathlib import Path
    import subprocess
    import sys
    root=Path(__file__).resolve().parents[2]
    source=tmp_path/"bad.s"
    output=tmp_path/"bad.hex"
    source.write_text("MOVI R1,5,\nHALT\n")
    run=subprocess.run([sys.executable,"-m","vegacore_asm",str(source),"-o",str(output)],
                       cwd=root,capture_output=True,text=True)
    assert run.returncode!=0
    assert str(source)+":1:" in run.stderr
    assert not output.exists()
    source.write_text("MOVI R1,5\nHALT\n")
    run=subprocess.run([sys.executable,"-m","vegacore_asm",str(source),"-o",str(output)],
                       cwd=root,capture_output=True,text=True)
    assert run.returncode==0,run.stderr
    m=Machine()
    m.load_program([int(line,16) for line in output.read_text().splitlines()])
    m.run()
    assert m.ctx[0].regs[1]==5
