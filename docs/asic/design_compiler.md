# Synopsys Design Compiler flow

`synthesis/dc/synth.tcl` is a starter flow for proprietary Design Compiler environments. Before running, set `TARGET_LIBRARY` to a legal local `.db` standard-cell library. The script analyzes/elaborates the RTL, sources the SDC, runs `compile_ultra`, and writes design/timing/area reports.

PDKs and foundry libraries are intentionally not distributed in this repository.
