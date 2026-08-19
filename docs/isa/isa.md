# VegaCore V2 ISA

The ISA defines 52 opcodes. V1-compatible opcodes occupy `0..34`; V2 extensions occupy `35..51`.

## Scalar and control

| Opcode | Mnemonic | Semantics |
|---:|---|---|
| 0 | NOP | no architectural effect |
| 1 | HALT | halt current context |
| 2 | MOVI | signed 16-bit immediate to scalar register |
| 3–10 | ADD/SUB/MUL/AND/OR/XOR/SHL/SHR | scalar ALU |
| 11–12 | LD/ST | word-addressed scalar memory |
| 13–14 | BEQ/BNE | PC-relative conditional branch |
| 15 | JUMP | absolute word-address target |
| 35 | ADDI | signed 11-bit add immediate |
| 36–37 | SLT/SLTU | signed/unsigned less-than |
| 50–51 | CSRREAD/CSRWRITE | performance/user CSR access |

## Vector

| Opcode(s) | Mnemonic(s) | Function |
|---:|---|---|
| 16–17 | VLD/VST | unit-stride vector memory |
| 18–27 | VADD, VSUB, VMUL, VMIN, VMAX, VAND, VOR, VXOR, VSHL, VSHR | vector-vector ALU |
| 28–29 | VSADD/VSMUL | vector-scalar arithmetic |
| 30 | VBROADCAST | scalar to active vector lanes |
| 31–32,39 | VCMPGT/VCMPLT/VCMPEQ | replace lane mask from compare |
| 33,41,42 | VREDSUM/VREDMIN/VREDMAX | reduction to scalar register |
| 34 | VSETMASK | set mask from scalar register |
| 38 | VMAC | `vd = vd + vs1*vs2` |
| 40 | VMASKNOT | invert valid mask bits |
| 43–44 | VLDS/VSTS | register-stride vector memory |
| 45 | VSETVL | set VL from scalar register, clamped to lane count |
| 46–47 | VSATADD/VSATSUB | signed saturating arithmetic |
| 48–49 | VMINU/VMAXU | unsigned min/max |

Predicable vector ALU operations update only lanes satisfying `lane < VL && mask[lane]`. Masked-off destination lanes are preserved.
