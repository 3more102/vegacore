module vegacore_rr_scheduler #(
  parameter int NUM_CONTEXTS=4
) (
  input logic clk,
  input logic rst_n,
  input logic [NUM_CONTEXTS-1:0] ready,
  input logic issue_accepted,
  output logic valid,
  output logic [$clog2(NUM_CONTEXTS)-1:0] selected
);
  localparam int CW=$clog2(NUM_CONTEXTS);
  logic [CW-1:0] last_q;
  integer k; integer idx; logic found;
  always_comb begin
    valid=1'b0; selected=last_q; found=1'b0;
    for(k=1;k<=NUM_CONTEXTS;k++) begin
      idx=(last_q+k)%NUM_CONTEXTS;
      if(!found && ready[idx]) begin valid=1'b1; selected=idx[CW-1:0]; found=1'b1; end
    end
  end
  always_ff @(posedge clk or negedge rst_n) begin
    if(!rst_n) last_q <= NUM_CONTEXTS-1;
    else if(valid && issue_accepted) last_q <= selected;
  end
endmodule
