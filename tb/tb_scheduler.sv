`timescale 1ns/1ps
module tb_scheduler;
  logic clk=0,rst_n=0,issue; logic [3:0] ready; logic valid; logic [1:0] selected;
  always #5 clk=~clk;
  vegacore_rr_scheduler #(.NUM_CONTEXTS(4)) dut(.clk(clk),.rst_n(rst_n),.ready(ready),.issue_accepted(issue),.valid(valid),.selected(selected));
  initial begin
    ready=4'b1111; issue=1;
    repeat(2) @(posedge clk); rst_n<=1;
    @(posedge clk); #1 if(selected!=0) $fatal(1,"expected 0 got %0d",selected);
    @(posedge clk); #1 if(selected!=1) $fatal(1,"expected 1 got %0d",selected);
    @(posedge clk); #1 if(selected!=2) $fatal(1,"expected 2 got %0d",selected);
    ready=4'b1001;
    @(posedge clk); #1 if(selected!=3) $fatal(1,"expected 3 got %0d",selected);
    @(posedge clk); #1 if(selected!=0) $fatal(1,"expected 0 got %0d",selected);
    $display("TB_PASS scheduler"); $finish;
  end
endmodule
