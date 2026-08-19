# ReLU using compare-to-mask and predicated add with zero.
MOVI R1, 0
MOVI R2, 8
MOVI R3, 0
VLD V0, [R1]
VBROADCAST V1, R3
VCMPGT V0, V1
VADD V2, V0, V1
VST V2, [R2]
HALT
