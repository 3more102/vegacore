# Intel Quartus flow

The Quartus starter is `fpga/intel/vegacore.qsf.template` plus `fpga/intel/build.sh`.

```bash
make fpga-intel DEVICE=<device-code>
```

A real board integration must add the correct device, clock, reset, I/O standards, and pin assignments. No Intel FPGA utilization/Fmax claim is made without original Quartus reports.
