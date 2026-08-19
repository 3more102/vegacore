package vegacore_pkg;
  parameter int XLEN = 32;
  typedef enum logic [5:0] {
    OP_NOP        = 6'd0,
    OP_HALT       = 6'd1,
    OP_MOVI       = 6'd2,
    OP_ADD        = 6'd3,
    OP_SUB        = 6'd4,
    OP_MUL        = 6'd5,
    OP_AND        = 6'd6,
    OP_OR         = 6'd7,
    OP_XOR        = 6'd8,
    OP_SHL        = 6'd9,
    OP_SHR        = 6'd10,
    OP_LD         = 6'd11,
    OP_ST         = 6'd12,
    OP_BEQ        = 6'd13,
    OP_BNE        = 6'd14,
    OP_JUMP       = 6'd15,
    OP_VLD        = 6'd16,
    OP_VST        = 6'd17,
    OP_VADD       = 6'd18,
    OP_VSUB       = 6'd19,
    OP_VMUL       = 6'd20,
    OP_VMIN       = 6'd21,
    OP_VMAX       = 6'd22,
    OP_VAND       = 6'd23,
    OP_VOR        = 6'd24,
    OP_VXOR       = 6'd25,
    OP_VSHL       = 6'd26,
    OP_VSHR       = 6'd27,
    OP_VSADD      = 6'd28,
    OP_VSMUL      = 6'd29,
    OP_VBROADCAST = 6'd30,
    OP_VCMPGT     = 6'd31,
    OP_VCMPLT     = 6'd32,
    OP_VREDSUM    = 6'd33,
    OP_VSETMASK   = 6'd34,
    OP_ADDI       = 6'd35,
    OP_SLT        = 6'd36,
    OP_SLTU       = 6'd37,
    OP_VMAC       = 6'd38,
    OP_VCMPEQ     = 6'd39,
    OP_VMASKNOT   = 6'd40,
    OP_VREDMIN    = 6'd41,
    OP_VREDMAX    = 6'd42,
    OP_VLDS       = 6'd43,
    OP_VSTS       = 6'd44,
    OP_VSETVL     = 6'd45,
    OP_VSATADD    = 6'd46,
    OP_VSATSUB    = 6'd47,
    OP_VMINU      = 6'd48,
    OP_VMAXU      = 6'd49,
    OP_CSRREAD    = 6'd50,
    OP_CSRWRITE   = 6'd51
  } opcode_e;

  function automatic logic signed [31:0] sx11(input logic [10:0] x);
    sx11 = {{21{x[10]}}, x};
  endfunction
  function automatic logic signed [31:0] sx16(input logic [15:0] x);
    sx16 = {{16{x[15]}}, x};
  endfunction
endpackage
