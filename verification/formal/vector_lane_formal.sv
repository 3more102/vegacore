module vector_lane_formal;
  import vegacore_pkg::*;
  logic [5:0] opcode; logic [31:0] a,b,scalar,acc,y;
  vegacore_vector_lane dut(.opcode(opcode),.a(a),.b(b),.scalar(scalar),.acc(acc),.y(y));
  always_comb begin
    opcode=$anyseq; a=$anyseq; b=$anyseq; scalar=$anyseq; acc=$anyseq;
    if(opcode==OP_VAND) assert(y==(a&b));
    if(opcode==OP_VOR) assert(y==(a|b));
    if(opcode==OP_VXOR) assert(y==(a^b));
    if(opcode==OP_VADD) assert(y==(a+b));
  end
endmodule
