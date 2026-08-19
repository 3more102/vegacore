module vegacore_fpga_top #(
  parameter int CLK_DIV_BITS=24,
  parameter string IMEM_INIT="",
  parameter string DMEM_INIT=""
)(input logic clk,input logic reset_n,output logic [3:0] led);
  logic done; logic [31:0] debug_pc; logic [1:0] debug_context;
  vegacore_top #(.IMEM_INIT(IMEM_INIT),.DMEM_INIT(DMEM_INIT)) u_core(
    .clk(clk),.rst_n(reset_n),.done(done),.debug_pc(debug_pc),.debug_context(debug_context));
  always_comb begin led[0]=done; led[1]=debug_context[0]; led[2]=debug_pc[0]; led[3]=debug_pc[3]; end
endmodule
