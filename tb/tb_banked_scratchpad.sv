`timescale 1ns/1ps
module tb_banked_scratchpad;
  localparam int LANES=8;
  localparam int WORDS=64;
  logic clk=0, rst_n=0;
  logic req_valid, req_ready, req_write;
  logic [LANES-1:0] req_active;
  logic [$clog2(WORDS)-1:0] req_addr [LANES];
  logic [31:0] req_wdata [LANES];
  logic rsp_valid;
  logic [31:0] rsp_rdata [LANES];
  logic [$clog2(LANES+1)-1:0] service_cycles;
  integer i;

  always #5 clk=~clk;

  vegacore_banked_scratchpad #(.WORDS(WORDS),.NUM_LANES(LANES),.NUM_BANKS(8)) dut(
    .clk(clk),.rst_n(rst_n),.req_valid(req_valid),.req_ready(req_ready),.req_write(req_write),
    .req_active(req_active),.req_addr(req_addr),.req_wdata(req_wdata),
    .rsp_valid(rsp_valid),.rsp_rdata(rsp_rdata),.service_cycles(service_cycles));

  task automatic launch(input logic write_mode);
    begin
      while(!req_ready) @(posedge clk);
      req_write=write_mode; req_valid=1'b1;
      @(posedge clk); req_valid=1'b0;
      while(!rsp_valid) @(posedge clk);
    end
  endtask

  initial begin
    req_valid=0; req_write=0; req_active='0;
    for(i=0;i<LANES;i=i+1) begin req_addr[i]='0; req_wdata[i]='0; end
    repeat(3) @(posedge clk); rst_n=1;

    // Conflict-free unit-stride store: one lane per bank.
    req_active='1;
    for(i=0;i<LANES;i=i+1) begin req_addr[i]=i; req_wdata[i]=32'h100+i; end
    launch(1'b1);
    if(service_cycles!==1) $fatal(1,"unit-stride expected 1 service cycle, got %0d",service_cycles);

    // Read back the same unit-stride locations.
    for(i=0;i<LANES;i=i+1) req_addr[i]=i;
    launch(1'b0);
    if(service_cycles!==1) $fatal(1,"unit-stride read expected 1 service cycle, got %0d",service_cycles);
    for(i=0;i<LANES;i=i+1) if(rsp_rdata[i]!==32'h100+i) $fatal(1,"readback mismatch lane %0d",i);

    // Every address maps to bank 0: one lane can be serviced per cycle.
    for(i=0;i<LANES;i=i+1) begin req_addr[i]=i*8; req_wdata[i]=32'h200+i; end
    launch(1'b1);
    if(service_cycles!==LANES) $fatal(1,"conflicted access expected %0d cycles, got %0d",LANES,service_cycles);

    $display("PASS: banked scratchpad conflict serialization");
    $finish;
  end
endmodule
