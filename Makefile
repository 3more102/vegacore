PYTHON ?= python3
SEED ?= 193724
PART ?=
DEVICE ?=

.PHONY: help setup test demos demo benchmark memory-benchmark timing-benchmark random rtl-test banked-rtl-test scoreboard-rtl-test verilator formal synth-yosys fpga-xilinx fpga-intel openroad verify-all clean
help:
	@echo "VegaCore targets:"
	@echo "  setup        Create .venv and install editable package + pytest"
	@echo "  test         Run the 62 Python regression cases"
	@echo "  demos        Assemble all 8 checked-in examples and generate matmul"
	@echo "  demo         Run vector-add demo on the golden model"
	@echo "  benchmark    Run 9 architectural-model benchmarks"
	@echo "  memory-benchmark  Generate bank-conflict timing study"
	@echo "  timing-benchmark  Generate latency/scoreboard timing study"
	@echo "  random       Run deterministic random model regression"
	@echo "  rtl-test     Icarus smoke simulation when iverilog/vvp are installed"
	@echo "  banked-rtl-test  Standalone banked-scratchpad Icarus test"
	@echo "  scoreboard-rtl-test  Standalone dependency-scoreboard Icarus test"
	@echo "  verilator    Lint RTL when Verilator is installed"
	@echo "  formal       Run two SymbiYosys jobs when sby is installed"
	@echo "  synth-yosys  Run generic technology-independent Yosys synthesis"
	@echo "  fpga-xilinx  Vivado build; pass PART=<device>"
	@echo "  fpga-intel   Quartus build; pass DEVICE=<device>"
	@echo "  openroad     ORFS/SKY130 starter; set OPENROAD_FLOW_ROOT"
	@echo "  verify-all   Generate results/test_summary.md"
setup:
	$(PYTHON) -m venv .venv
	.venv/bin/python -m pip install -U pip
	.venv/bin/python -m pip install -e '.[dev]'
test:
	$(PYTHON) -m pytest -q verification/tests
demos:
	$(PYTHON) scripts/build_examples.py
	$(PYTHON) scripts/gen_matmul.py
demo: demos
	$(PYTHON) scripts/run_demo.py
benchmark:
	$(PYTHON) scripts/benchmark.py
memory-benchmark:
	$(PYTHON) scripts/memory_benchmark.py
timing-benchmark:
	$(PYTHON) scripts/timing_benchmark.py
random:
	$(PYTHON) scripts/run_random.py --seed $(SEED) --count 100
rtl-test: demos
	@if command -v iverilog >/dev/null 2>&1 && command -v vvp >/dev/null 2>&1; then \
		mkdir -p build && iverilog -g2012 -o build/vegacore_tb.vvp -s tb_vegacore -f rtl/files.f tb/tb_vegacore.sv && vvp build/vegacore_tb.vvp; \
	else echo "NOT RUN: iverilog/vvp not installed"; fi
banked-rtl-test:
	@if command -v iverilog >/dev/null 2>&1 && command -v vvp >/dev/null 2>&1; then \
		mkdir -p build && iverilog -g2012 -o build/banked_scratchpad_tb.vvp -s tb_banked_scratchpad rtl/memory/banked_scratchpad.sv tb/tb_banked_scratchpad.sv && vvp build/banked_scratchpad_tb.vvp; \
	else echo "NOT RUN: iverilog/vvp not installed"; fi
scoreboard-rtl-test:
	@if command -v iverilog >/dev/null 2>&1 && command -v vvp >/dev/null 2>&1; then \
		mkdir -p build && iverilog -g2012 -o build/dependency_scoreboard_tb.vvp -s tb_dependency_scoreboard rtl/scheduler/dependency_scoreboard.sv tb/tb_dependency_scoreboard.sv && vvp build/dependency_scoreboard_tb.vvp; \
	else echo "NOT RUN: iverilog/vvp not installed"; fi
verilator:
	@if command -v verilator >/dev/null 2>&1; then verilator --lint-only -Wall -Wno-fatal --top-module vegacore_top -f rtl/files.f; else echo "NOT RUN: verilator not installed"; fi
formal:
	@if command -v sby >/dev/null 2>&1; then sby -f verification/formal/vector_lane.sby && sby -f verification/formal/scheduler.sby; else echo "NOT RUN: SymbiYosys/sby not installed"; fi
synth-yosys:
	@if command -v yosys >/dev/null 2>&1; then mkdir -p build && yosys -s synthesis/yosys/vegacore.ys | tee results/yosys.log; else echo "NOT RUN: yosys not installed"; fi
fpga-xilinx:
	@if command -v vivado >/dev/null 2>&1 && [ -n "$(PART)" ]; then vivado -mode batch -source fpga/xilinx/build.tcl -tclargs $(PART); else echo "NOT RUN: Vivado missing or PART not set"; fi
fpga-intel:
	@if command -v quartus_sh >/dev/null 2>&1 && [ -n "$(DEVICE)" ]; then DEVICE=$(DEVICE) bash fpga/intel/build.sh; else echo "NOT RUN: Quartus missing or DEVICE not set"; fi
openroad:
	@if [ -n "$$OPENROAD_FLOW_ROOT" ]; then bash physical_design/openroad/run.sh; else echo "NOT RUN: OPENROAD_FLOW_ROOT not set"; fi
verify-all:
	$(PYTHON) scripts/verify_all.py
clean:
	rm -rf build .pytest_cache .venv **/__pycache__ verification/formal/*/ results/regression/verify_logs/*.log
