`timescale 1ns/1ps
module tb_banked_scratchpad #(
  parameter int LANES=8,
  parameter int BANKS=8,
  parameter int WORDS=64
);
  logic clk=0, rst_n=0;
  logic req_valid, req_ready, req_write;
  logic [LANES-1:0] req_active;
  logic [$clog2(WORDS)-1:0] req_addr [LANES];
  logic [31:0] req_wdata [LANES];
  logic rsp_valid;
  // Module output is an unpacked array; use a net at the testbench boundary.
  wire [31:0] rsp_rdata [LANES];
  logic [$clog2(LANES+1)-1:0] service_cycles;
  integer i, trial;

  always #5 clk=~clk;

  vegacore_banked_scratchpad #(.WORDS(WORDS),.NUM_LANES(LANES),.NUM_BANKS(BANKS)) dut(
    .clk(clk),.rst_n(rst_n),.req_valid(req_valid),.req_ready(req_ready),.req_write(req_write),
    .req_active(req_active),.req_addr(req_addr),.req_wdata(req_wdata),
    .rsp_valid(rsp_valid),.rsp_rdata(rsp_rdata),.service_cycles(service_cycles));

  task automatic launch(input logic write_mode);
    integer waits;
    begin
      // Drive requests on the falling edge and hold through the sample edge.
      // Observe responses on a falling edge, after nonblocking assignments.
      @(negedge clk);
      waits=0;
      while(!req_ready) begin
        @(negedge clk); waits=waits+1;
        if(waits>LANES+2) $fatal(1,"timed out waiting for ready");
      end
      req_write=write_mode; req_valid=1'b1;
      @(negedge clk); req_valid=1'b0;
      waits=0;
      while(!rsp_valid) begin
        @(negedge clk); waits=waits+1;
        if(waits>LANES+2) $fatal(1,"timed out waiting for response");
      end
    end
  endtask

  task automatic exercise(input integer t, input integer stride,
                          input logic [LANES-1:0] mask);
    integer lane, other, bank, expected, count;
    logic [31:0] expected_data;
    begin
      req_active=mask;
      for(lane=0;lane<LANES;lane=lane+1) begin
        req_addr[lane]=(3*t + lane*stride)%WORDS;
        req_wdata[lane]=32'h10000000 + t*LANES + lane;
      end
      // A bank services at most one active request per cycle. Compute the
      // maximum occupancy independently of the DUT's arbitration routine.
      expected=0;
      for(bank=0;bank<BANKS;bank=bank+1) begin
        count=0;
        for(lane=0;lane<LANES;lane=lane+1)
          if(req_active[lane] && req_addr[lane]%BANKS==bank) count=count+1;
        if(count>expected) expected=count;
      end
      launch(1'b1);
      if(service_cycles!==expected)
        $fatal(1,"store case %0d expected %0d service cycles, got %0d",t,expected,service_cycles);
      $display("TRACE %0d W %0d %0d %0d",t,stride,mask,service_cycles);
      launch(1'b0);
      if(service_cycles!==expected)
        $fatal(1,"load case %0d expected %0d service cycles, got %0d",t,expected,service_cycles);
      $display("TRACE %0d R %0d %0d %0d",t,stride,mask,service_cycles);
      for(lane=0;lane<LANES;lane=lane+1) begin
        if(req_active[lane]) begin
          // Duplicate-address stores are serialized by ascending lane index.
          expected_data=req_wdata[lane];
          for(other=lane+1;other<LANES;other=other+1)
            if(req_active[other] && req_addr[other]==req_addr[lane])
              expected_data=req_wdata[other];
          if(rsp_rdata[lane]!==expected_data)
            $fatal(1,"readback mismatch case %0d lane %0d",t,lane);
          $display("VALUE %0d %0d %0d %08h",t,lane,req_addr[lane],rsp_rdata[lane]);
        end
      end
    end
  endtask

  initial begin
    req_valid=0; req_write=0; req_active='0;
    for(i=0;i<LANES;i=i+1) begin req_addr[i]='0; req_wdata[i]='0; end
    repeat(3) @(negedge clk); rst_n=1;

    exercise(0,1,'1);       // Unit stride
    exercise(1,BANKS,'1);   // All lanes conflict
    exercise(2,0,'1);       // Duplicate-address stores
    exercise(3,1,'0);       // No active lanes
    for(trial=4;trial<68;trial=trial+1)
      exercise(trial,trial%(2*BANKS+1),(trial*37)^{LANES{1'b1}});

    $display("PASS: banked scratchpad conflict serialization");
    $finish;
  end

  initial begin
    #200000;
    $fatal(1,"banked scratchpad testbench watchdog expired");
  end
endmodule
