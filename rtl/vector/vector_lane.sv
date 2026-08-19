module vegacore_vector_lane (
  input  logic [5:0]  opcode,
  input  logic [31:0] a,
  input  logic [31:0] b,
  input  logic [31:0] scalar,
  input  logic [31:0] acc,
  output logic [31:0] y
);
  import vegacore_pkg::*;
  logic signed [32:0] ext;
  logic signed [31:0] sa, sb;
  always_comb begin
    sa = $signed(a); sb = $signed(b); ext = 33'sd0; y = 32'd0;
    unique case (opcode)
      OP_VADD:       y = a + b;
      OP_VSUB:       y = a - b;
      OP_VMUL:       y = a * b;
      OP_VMIN:       y = (sa < sb) ? a : b;
      OP_VMAX:       y = (sa > sb) ? a : b;
      OP_VAND:       y = a & b;
      OP_VOR:        y = a | b;
      OP_VXOR:       y = a ^ b;
      OP_VSHL:       y = a << b[4:0];
      OP_VSHR:       y = a >> b[4:0];
      OP_VSADD:      y = a + scalar;
      OP_VSMUL:      y = a * scalar;
      OP_VBROADCAST: y = scalar;
      OP_VMAC:       y = acc + (a * b);
      OP_VMINU:      y = (a < b) ? a : b;
      OP_VMAXU:      y = (a > b) ? a : b;
      OP_VSATADD: begin
        ext = {sa[31],sa} + {sb[31],sb};
        if (ext > 33'sd2147483647) y = 32'h7fffffff;
        else if (ext < -33'sd2147483648) y = 32'h80000000;
        else y = ext[31:0];
      end
      OP_VSATSUB: begin
        ext = {sa[31],sa} - {sb[31],sb};
        if (ext > 33'sd2147483647) y = 32'h7fffffff;
        else if (ext < -33'sd2147483648) y = 32'h80000000;
        else y = ext[31:0];
      end
      default: y = 32'd0;
    endcase
  end
endmodule
