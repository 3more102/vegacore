import subprocess
import sys
from pathlib import Path

import pytest

from tools.assembler.core import AssemblyError, assemble_text


@pytest.mark.parametrize("source", ["CLR", "clr", "CLR R1, R2", "clr R3, 17", "CLR R4, [R5]"])
def test_clr_wrong_operand_count_has_assembly_diagnostic(source):
    with pytest.raises(AssemblyError, match=r"test.s:2: CLR expects 1 operand"):
        assemble_text("NOP\n" + source + "\n", "test.s")


@pytest.mark.parametrize("register", [0, 1, 15, 31])
def test_clr_valid_encoding(register):
    assert assemble_text(f"clr r{register}").words == [(2 << 26) | (register << 21)]


def test_cli_does_not_publish_invalid_clr(tmp_path):
    source = tmp_path / "bad.s"
    source.write_text("CLR R1, R2\n")
    output = tmp_path / "bad.hex"
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run([sys.executable, "-m", "vegacore_asm", str(source), "-o", str(output)],
                            cwd=root, capture_output=True, text=True)
    assert result.returncode != 0
    assert "CLR expects 1 operand" in result.stderr
    assert not output.exists()
