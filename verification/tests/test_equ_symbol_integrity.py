import subprocess
import sys
from pathlib import Path

import pytest

from tools.assembler.core import AssemblyError, assemble_text


@pytest.mark.parametrize("source", [
    ".equ N, 1\n.equ N, 2",
    ".equ N, 1\n.equ N, 1",
    "N: NOP\n.equ N, 2",
    "N: NOP\n.equ N, 0",
])
def test_equ_duplicate_symbol_is_rejected(source):
    with pytest.raises(AssemblyError, match=r"input.s:2: duplicate symbol N"):
        assemble_text(source, "input.s")


@pytest.mark.parametrize("name", ["1", "1bad", "0x10", "bad-name", "bad name"])
def test_equ_invalid_identifier_cannot_shadow_immediate(name):
    with pytest.raises(AssemblyError, match=r"input.s:1: invalid constant name"):
        assemble_text(f".equ {name}, 17\nMOVI R1, {name}", "input.s")


def test_equ_and_label_valid_resolution():
    result = assemble_text(".equ N, 7\nstart: NOP\n.equ A, start\n.equ B, N\nMOVI R1, A\nMOVI R2, B\n")
    assert result.symbols == {"N": 7, "A": 0, "B": 7, "start": 0}
    assert result.words == [0, (2 << 26) | (1 << 21), (2 << 26) | (2 << 21) | 7]


def test_cli_does_not_publish_duplicate_equ(tmp_path):
    source = tmp_path / "bad.s"
    source.write_text(".equ X, 1\n.equ X, 2\nMOVI R1, X\n")
    output = tmp_path / "bad.hex"
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run([sys.executable, "-m", "vegacore_asm", str(source), "-o", str(output)],
                            cwd=root, capture_output=True, text=True)
    assert result.returncode != 0
    assert "duplicate symbol X" in result.stderr
    assert not output.exists()
