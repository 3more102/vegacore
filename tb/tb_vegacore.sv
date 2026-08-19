`timescale 1ns/1ps
module tb_vegacore;
  logic clk=0; logic rst_n=0; logic done; logic [31:0] debug_pc; logic [1:0] debug_context;
  always #5 clk=~clk;
  vegacore_top #(.NUM_LANES(8),.NUM_VREGS(16),.NUM_CONTEXTS(4),.ACTIVE_CONTEXTS(1),.IMEM_INIT("build/vector_add.hex")) dut(
    .clk(clk),.rst_n(rst_n),.done(done),.debug_pc(debug_pc),.debug_context(debug_context));
  integer i; integer timeout;
  initial begin
    $dumpfile("build/vegacore.vcd"); $dumpvars(0,tb_vegacore);
    for(i=0;i<8;i++) begin
      dut.u_core.u_dmem.mem[i]=i+1;
      dut.u_core.u_dmem.mem[8+i]=11+i;
      dut.u_core.u_dmem.mem[16+i]=0;
    end
    repeat(3) @(posedge clk); rst_n<=1'b1;
    timeout=0;
    while(!done && timeout<200) begin @(posedge clk); timeout=timeout+1; end
    if(!done) $fatal(1,"timeout");
    for(i=0;i<8;i++) begin
      if(dut.u_core.u_dmem.mem[16+i] !== ((i+1)+(11+i)))
        $fatal(1,"lane %0d mismatch: got %0d",i,dut.u_core.u_dmem.mem[16+i]);
    end
    $display("TB_PASS vector_add"); $finish;
  end
endmodule
