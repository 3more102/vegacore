# Scalar baseline for C[i] = A[i] + B[i], i=0..7.
# 5 setup + 8*9 loop + HALT = 78 architectural instructions.
MOVI R1, 0
MOVI R2, 8
MOVI R3, 16
MOVI R4, 0
MOVI R5, 8
loop:
LD   R6, [R1]
LD   R7, [R2]
ADD  R8, R6, R7
ST   R8, [R3]
ADDI R1, R1, 1
ADDI R2, R2, 1
ADDI R3, R3, 1
ADDI R4, R4, 1
BNE  R4, R5, loop
HALT
