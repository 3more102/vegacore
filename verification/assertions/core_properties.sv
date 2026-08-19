module vegacore_core_properties #(
  parameter int NUM_CONTEXTS=4
)(input logic clk,input logic rst_n,input logic done,input logic [31:0] debug_pc,input logic [$clog2(NUM_CONTEXTS)-1:0] debug_context);
  default clocking cb @(posedge clk); endclocking
  default disable iff(!rst_n);
  ap_context_range: assert property (debug_context < NUM_CONTEXTS);
  ap_done_stable: assert property (done |=> done);
endmodule
