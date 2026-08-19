module vegacore_decoder (
  input  logic [31:0] instruction,
  output logic [5:0]  opcode,
  output logic [4:0]  rd,
  output logic [4:0]  rs1,
  output logic [4:0]  rs2,
  output logic signed [31:0] imm11,
  output logic signed [31:0] imm16,
  output logic [25:0] target26
);
  always_comb begin
    opcode   = instruction[31:26];
    rd       = instruction[25:21];
    rs1      = instruction[20:16];
    rs2      = instruction[15:11];
    imm11    = {{21{instruction[10]}}, instruction[10:0]};
    imm16    = {{16{instruction[15]}}, instruction[15:0]};
    target26 = instruction[25:0];
  end
endmodule
