# Usage: vivado -mode batch -source fpga/xilinx/build.tcl -tclargs <PART>
set part [lindex $argv 0]
if {$part eq ""} { error "Pass a Xilinx part, e.g. xc7a35tcpg236-1" }
create_project vegacore build/vivado -part $part -force
set_property target_language Verilog [current_project]
add_files [split [exec cat rtl/files.f] "\n"]
add_files fpga/common/vegacore_fpga_top.sv
set_property top vegacore_fpga_top [current_fileset]
if {[file exists fpga/xilinx/pins.xdc]} { add_files -fileset constrs_1 fpga/xilinx/pins.xdc }
synth_design -top vegacore_fpga_top -part $part
report_utilization -file results/vivado_utilization.rpt
report_timing_summary -file results/vivado_timing_synth.rpt
opt_design
place_design
route_design
report_timing_summary -file results/vivado_timing_route.rpt
report_utilization -file results/vivado_utilization_route.rpt
write_bitstream -force build/vegacore.bit
