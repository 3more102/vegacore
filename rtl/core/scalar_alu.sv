module vegacore_scalar_alu (
  input  logic [5:0]  opcode,
  input  logic [31:0] a,
  input  logic [31:0] b,
  output logic [31:0] y
);
  import vegacore_pkg::*;
  always_comb begin
    unique case (opcode)
      OP_ADD:  y = a + b;
      OP_SUB:  y = a - b;
      OP_MUL:  y = a * b;
      OP_AND:  y = a & b;
      OP_OR:   y = a | b;
      OP_XOR:  y = a ^ b;
      OP_SHL:  y = a << b[4:0];
      OP_SHR:  y = a >> b[4:0];
      OP_SLT:  y = ($signed(a) < $signed(b)) ? 32'd1 : 32'd0;
      OP_SLTU: y = (a < b) ? 32'd1 : 32'd0;
      default: y = 32'd0;
    endcase
  end
endmodule
