module rr_scheduler_formal;
  localparam int N=4; logic clk=0,rst_n=0,issue=1; logic [N-1:0] ready; logic valid; logic [1:0] selected;
  always #1 clk=~clk;
  vegacore_rr_scheduler #(.NUM_CONTEXTS(N)) dut(.clk(clk),.rst_n(rst_n),.ready(ready),.issue_accepted(issue),.valid(valid),.selected(selected));
  always_comb ready=$anyseq;
  always_ff @(posedge clk) begin
    rst_n<=1'b1;
    if(rst_n && valid) assert(ready[selected]);
    if(rst_n && ready=='0) assert(!valid);
  end
endmodule
