# Generic Yosys synthesis

`make synth-yosys` runs `synthesis/yosys/vegacore.ys` when Yosys is installed. The flow elaborates the full RTL hierarchy, performs generic technology-independent optimization, reports statistics, and writes a generic synthesized Verilog netlist plus JSON representation under `build/`.

This generic run is not a standard-cell PPA result. Technology mapping requires a characterized library and target-specific constraints.
