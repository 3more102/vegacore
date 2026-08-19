# Eight-lane vector add: 8 architectural instructions.
MOVI R1, 0
MOVI R2, 8
MOVI R3, 16
VLD  V0, [R1]
VLD  V1, [R2]
VADD V2, V0, V1
VST  V2, [R3]
HALT
