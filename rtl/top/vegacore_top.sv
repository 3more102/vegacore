module vegacore_top #(
  parameter int NUM_LANES=8,
  parameter int NUM_VREGS=16,
  parameter int NUM_CONTEXTS=4,
  parameter int ACTIVE_CONTEXTS=1,
  parameter string IMEM_INIT="",
  parameter string DMEM_INIT=""
) (
  input logic clk,
  input logic rst_n,
  output logic done,
  output logic [31:0] debug_pc,
  output logic [$clog2(NUM_CONTEXTS)-1:0] debug_context
);
  vegacore_core #(.NUM_LANES(NUM_LANES),.NUM_VREGS(NUM_VREGS),.NUM_CONTEXTS(NUM_CONTEXTS),.ACTIVE_CONTEXTS(ACTIVE_CONTEXTS),.IMEM_INIT(IMEM_INIT),.DMEM_INIT(DMEM_INIT))
    u_core(.clk(clk),.rst_n(rst_n),.done(done),.debug_pc(debug_pc),.debug_context(debug_context));
endmodule
