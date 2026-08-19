#!/usr/bin/env bash
set -euo pipefail
: "${OPENROAD_FLOW_ROOT:?Set OPENROAD_FLOW_ROOT to OpenROAD-flow-scripts root}"
if ! command -v yosys >/dev/null; then echo 'yosys not found'; exit 2; fi
yosys -s synthesis/yosys/vegacore.ys
mkdir -p "$OPENROAD_FLOW_ROOT/flow/designs/src/vegacore"
cp build/vegacore_synth.v "$OPENROAD_FLOW_ROOT/flow/designs/src/vegacore/vegacore_top.v"
make -C "$OPENROAD_FLOW_ROOT/flow" DESIGN_CONFIG="$(pwd)/physical_design/openroad/config.mk"
