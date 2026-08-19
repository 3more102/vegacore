# Add only even-numbered lanes; masked-off destination lanes remain unchanged.
MOVI R1, 0
MOVI R2, 8
MOVI R3, 16
MOVI R4, 0x55
VLD  V0, [R1]
VLD  V1, [R2]
VSETMASK R4
VADD V2, V0, V1
VST  V2, [R3]
HALT
