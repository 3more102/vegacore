# OpenROAD / SKY130 integration

`physical_design/openroad/` provides an OpenROAD-flow-scripts (ORFS) integration starter targeting the public `sky130hd` platform when an external ORFS/PDK environment is installed.

```bash
export OPENROAD_FLOW_ROOT=/path/to/OpenROAD-flow-scripts
make openroad
```

The flow first creates a generic synthesized netlist, then delegates floorplanning, placement, CTS, routing, extraction, and reporting to ORFS. PDK/tool revisions should be pinned before publishing any PPA result.

No area, power, WNS/TNS, routed DEF/GDS, DRC, or LVS result is claimed merely because this starter exists.
