`timescale 1ns/1ps
module tb_dependency_scoreboard;
  localparam int NS=32, NV=16;
  logic clk=0, rst_n=0;
  logic issue_valid, issue_ready, issue_fire, complete_valid;
  logic [NS-1:0] issue_scalar_src, issue_scalar_dst, complete_scalar_dst, scalar_busy;
  logic [NV-1:0] issue_vector_src, issue_vector_dst, complete_vector_dst, vector_busy;

  always #5 clk = ~clk;

  vegacore_dependency_scoreboard #(.NUM_SREGS(NS),.NUM_VREGS(NV)) dut(
    .clk(clk),.rst_n(rst_n),.issue_valid(issue_valid),
    .issue_scalar_src(issue_scalar_src),.issue_scalar_dst(issue_scalar_dst),
    .issue_vector_src(issue_vector_src),.issue_vector_dst(issue_vector_dst),
    .issue_ready(issue_ready),.issue_fire(issue_fire),
    .complete_valid(complete_valid),.complete_scalar_dst(complete_scalar_dst),
    .complete_vector_dst(complete_vector_dst),.scalar_busy(scalar_busy),.vector_busy(vector_busy));

  task clear_inputs;
    begin
      issue_valid=0; complete_valid=0;
      issue_scalar_src='0; issue_scalar_dst='0; complete_scalar_dst='0;
      issue_vector_src='0; issue_vector_dst='0; complete_vector_dst='0;
    end
  endtask

  initial begin
    clear_inputs();
    repeat(2) @(posedge clk); rst_n=1; @(posedge clk);

    // Issue a writer to scalar R5.
    issue_valid=1; issue_scalar_dst[5]=1; #1;
    if(!issue_ready) $fatal(1,"initial writer should issue");
    @(posedge clk); clear_inputs(); #1;
    if(!scalar_busy[5]) $fatal(1,"R5 must be busy after issue");

    // RAW reader must stall.
    issue_valid=1; issue_scalar_src[5]=1; #1;
    if(issue_ready) $fatal(1,"RAW reader must stall");

    // Completion can clear and permit a same-cycle dependent issue.
    complete_valid=1; complete_scalar_dst[5]=1; #1;
    if(!issue_ready) $fatal(1,"same-cycle completion should release dependency");
    @(posedge clk); clear_inputs(); #1;

    // Vector WAW hazard.
    issue_valid=1; issue_vector_dst[3]=1; #1;
    if(!issue_ready) $fatal(1,"vector writer should issue");
    @(posedge clk); clear_inputs();
    issue_valid=1; issue_vector_dst[3]=1; #1;
    if(issue_ready) $fatal(1,"vector WAW must stall");

    // R0 destination never becomes busy.
    complete_valid=1; complete_vector_dst[3]=1; issue_vector_dst='0;
    issue_scalar_dst[0]=1; #1;
    if(!issue_ready) $fatal(1,"R0 write should not block");
    @(posedge clk); clear_inputs(); #1;
    if(scalar_busy[0]) $fatal(1,"R0 must never be busy");

    $display("PASS: dependency scoreboard directed test");
    $finish;
  end
endmodule
