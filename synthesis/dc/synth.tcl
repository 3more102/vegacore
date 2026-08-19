# Synopsys Design Compiler starter. Requires a user-provided standard-cell library.
set TOP vegacore_top
set RTL [list \
  rtl/packages/vegacore_pkg.sv rtl/frontend/decoder.sv rtl/core/scalar_alu.sv \
  rtl/vector/vector_lane.sv rtl/vector/vector_alu.sv rtl/vector/mask_unit.sv rtl/vector/reduction_unit.sv \
  rtl/scheduler/rr_scheduler.sv rtl/memory/instruction_memory.sv rtl/memory/data_scratchpad.sv \
  rtl/csr/perf_counters.sv rtl/core/vegacore_core.sv rtl/top/vegacore_top.sv]
if {![info exists TARGET_LIBRARY]} { error "Set TARGET_LIBRARY to a .db library before running" }
set_app_var target_library $TARGET_LIBRARY
set_app_var link_library "* $TARGET_LIBRARY"
analyze -format sverilog $RTL
elaborate $TOP
current_design $TOP
link
source constraints/vegacore.sdc
check_design > results/dc_check_design.rpt
compile_ultra
report_qor > results/dc_qor.rpt
report_area > results/dc_area.rpt
report_timing -max_paths 20 > results/dc_timing.rpt
write -format verilog -hierarchy -output build/vegacore_dc.v
write_sdc build/vegacore_dc.sdc
