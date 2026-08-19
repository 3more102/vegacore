# Sum eight values -> memory[8]
MOVI R1, 0
MOVI R2, 8
VLD V0, [R1]
VREDSUM R3, V0
ST R3, [R2]
HALT
