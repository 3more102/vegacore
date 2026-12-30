"""Invalid image loads must not corrupt the current machine."""
import pytest
from model.machine import Machine, MachineError


@pytest.mark.parametrize('start', [-1, -2, -100])
def test_negative_program_address_rejected_without_mutation(start):
    machine = Machine(mem_words=4)
    machine.load_program([10, 20, 30])
    before = machine.program.copy()
    with pytest.raises(MachineError):
        machine.load_program([101, 102], start=start)
    assert machine.program == before


@pytest.mark.parametrize('start, words', [(3, [90, 91]), (2, [6, 7, 8]), (4, [99]), (-1, [1])])
def test_invalid_data_range_is_atomic(start, words):
    machine = Machine(mem_words=4)
    machine.load_data([10, 20, 30, 40])
    before = machine.mem.copy()
    with pytest.raises(MachineError):
        machine.load_data(iter(words), start=start)
    assert machine.mem == before


def test_data_iterator_error_is_atomic():
    machine = Machine(mem_words=4)
    machine.load_data([10, 20, 30, 40])
    before = machine.mem.copy()
    def bad_words():
        yield 99
        raise RuntimeError('incomplete image')
    with pytest.raises(RuntimeError, match='incomplete image'):
        machine.load_data(bad_words(), start=1)
    assert machine.mem == before


def test_valid_loads_preserve_existing_semantics():
    machine = Machine(mem_words=4)
    machine.load_program(iter([1, 2, 3]))
    machine.load_program(iter([-1]), start=2)
    assert machine.program == [1, 2, 0xffffffff]
    machine.load_program(iter([0x100000001]), start=5)
    assert machine.program == [1, 2, 0xffffffff, 0, 0, 1]
    machine.load_program(iter([7, 8]), start=0)
    assert machine.program == [7, 8]
    machine.load_data(iter([1, 2, 3, 4]))
    machine.load_data(iter([-2, 0x100000008]), start=1)
    assert machine.mem == [1, 0xfffffffe, 8, 4]
    machine.load_data([], start=4)
    assert machine.mem == [1, 0xfffffffe, 8, 4]
