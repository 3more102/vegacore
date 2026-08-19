# Xilinx Vivado flow

`fpga/common/vegacore_fpga_top.sv` provides a minimal board-facing wrapper. `fpga/xilinx/build.tcl` creates a Vivado project, synthesizes, places, routes, reports timing/utilization, and writes a bitstream when a valid device and pin constraints are supplied.

```bash
make fpga-xilinx PART=xc7a35tcpg236-1
```

Copy `fpga/xilinx/pins.xdc.example` to `pins.xdc` and assign board-specific clock/reset/LED pins. No board-specific Fmax or utilization is committed until an original report is produced.
