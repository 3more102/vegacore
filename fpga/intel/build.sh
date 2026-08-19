#!/usr/bin/env bash
set -euo pipefail
: "${DEVICE:?Set DEVICE to an Intel FPGA device code}"
mkdir -p build/quartus
cp fpga/intel/vegacore.qsf.template build/quartus/vegacore.qsf
printf 'set_global_assignment -name DEVICE %s\n' "$DEVICE" >> build/quartus/vegacore.qsf
(cd build/quartus && quartus_sh --flow compile vegacore)
