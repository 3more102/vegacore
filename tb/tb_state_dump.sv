`timescale 1ns/1ps
module tb_state_dump;
  logic clk=0,rst_n=0,done; logic [31:0] debug_pc; logic [1:0] debug_context;
  string program_file,data_file,state_file; integer fd; integer i,j; integer timeout;
  always #5 clk=~clk;
  vegacore_top #(.NUM_LANES(8),.NUM_VREGS(16),.NUM_CONTEXTS(4),.ACTIVE_CONTEXTS(1)) dut(
    .clk(clk),.rst_n(rst_n),.done(done),.debug_pc(debug_pc),.debug_context(debug_context));
  initial begin
    if(!$value$plusargs("PROGRAM=%s",program_file)) program_file="build/vector_add.hex";
    if(!$value$plusargs("DATA=%s",data_file)) data_file="build/vector_data.hex";
    if(!$value$plusargs("STATE=%s",state_file)) state_file="build/rtl_state.txt";
    $readmemh(program_file,dut.u_core.u_imem.mem);
    $readmemh(data_file,dut.u_core.u_dmem.mem);
    repeat(3) @(posedge clk); rst_n<=1;
    timeout=0; while(!done && timeout<100000) begin @(posedge clk); timeout=timeout+1; end
    if(!done) $fatal(1,"timeout");
    fd=$fopen(state_file,"w");
    $fwrite(fd,"PC %08x\n",dut.u_core.pc_q[0]);
    $fwrite(fd,"MASK %08x\n",dut.u_core.mask_q[0]);
    $fwrite(fd,"VL %0d\n",dut.u_core.vl_q[0]);
    for(i=0;i<32;i++) $fwrite(fd,"R %0d %08x\n",i,dut.u_core.sreg_q[0][i]);
    for(i=0;i<16;i++) for(j=0;j<8;j++) $fwrite(fd,"V %0d %0d %08x\n",i,j,dut.u_core.vreg_q[0][i][j]);
    for(i=0;i<256;i++) $fwrite(fd,"M %0d %08x\n",i,dut.u_core.u_dmem.mem[i]);
    $fclose(fd); $display("STATE_DUMP_PASS"); $finish;
  end
endmodule
