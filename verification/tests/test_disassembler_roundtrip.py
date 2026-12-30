"""Lossless disassembly of arbitrary 32-bit code images."""
import pytest
from tools.assembler.core import assemble_text
from tools.disassembler.core import disassemble, disassemble_word


@pytest.mark.parametrize('word', [
    0x00000001, 0x04000800, 0x08100000, 0x0c000001,
    0x2c000800, 0x40000800, 0x88010000, 0xc8000020,
    0xcc01001f, 0xfc123456, -1, 0x100000000,
])
def test_noncanonical_word_roundtrips(word):
    result = disassemble_word(word)
    normalized = word & 0xffffffff
    # Zero extended 33-bit value is a canonical NOP.
    if normalized:
        assert result == f'.word 0x{normalized:08x}'
    assert assemble_text(result).words == [normalized]


@pytest.mark.parametrize('source', [
    'NOP', 'HALT', 'MOVI R31, -32768', 'ADD R1, R2, R3',
    'ADDI R3, R4, -1024', 'LD R8, [R9+1023]',
    'VLD V15, [R1]', 'VADD V15, V14, V13',
    'VLDS V7, [R2], R3', 'VSETVL R1', 'CSRWRITE 31, R8', 'CSRREAD R1, 0',
])
def test_canonical_word_stays_mnemonic(source):
    words = assemble_text(source).words
    rendered = disassemble(words)
    assert not rendered[0].startswith('.word')
    assert assemble_text('\n'.join(rendered)).words == words


def test_mixed_branch_addresses_preserved():
    source = 'MOVI R1, 7\n.word 0x04000001\nBNE R1, R0, 0\nHALT\n'
    words = assemble_text(source).words
    rendered = disassemble(words)
    assert rendered[1] == '.word 0x04000001'
    assert rendered[2] == 'BNE R1, R0, 0'
    assert assemble_text('\n'.join(rendered)).words == words
