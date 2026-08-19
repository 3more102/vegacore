# OpenROAD-flow-scripts integration starter.
# Usage: make openroad OPENROAD_FLOW_ROOT=/path/to/OpenROAD-flow-scripts
export DESIGN_NAME = vegacore_top
export PLATFORM = sky130hd
export VERILOG_FILES = $(abspath build/vegacore_synth.v)
export SDC_FILE = $(abspath constraints/vegacore.sdc)
export CORE_UTILIZATION = 40
export PLACE_DENSITY = 0.50
