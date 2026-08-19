module vegacore_vector_alu #(
  parameter int NUM_LANES = 8
) (
  input  logic [5:0] opcode,
  input  logic [31:0] a [NUM_LANES],
  input  logic [31:0] b [NUM_LANES],
  input  logic [31:0] scalar,
  input  logic [31:0] acc [NUM_LANES],
  output logic [31:0] y [NUM_LANES]
);
  genvar i;
  generate
    for (i=0; i<NUM_LANES; i++) begin : g_lane
      vegacore_vector_lane u_lane(.opcode(opcode),.a(a[i]),.b(b[i]),.scalar(scalar),.acc(acc[i]),.y(y[i]));
    end
  endgenerate
endmodule
