module vegacore_data_scratchpad #(
  parameter int WORDS=4096,
  parameter int NUM_LANES=8,
  parameter string INIT_FILE=""
) (
  input logic clk,
  input logic scalar_we,
  input logic [$clog2(WORDS)-1:0] scalar_addr,
  input logic [31:0] scalar_wdata,
  output logic [31:0] scalar_rdata,
  input logic [NUM_LANES-1:0] lane_we,
  input logic [$clog2(WORDS)-1:0] lane_addr [NUM_LANES],
  input logic [31:0] lane_wdata [NUM_LANES],
  output logic [31:0] lane_rdata [NUM_LANES]
);
  logic [31:0] mem [0:WORDS-1]; integer i;
  initial begin if(INIT_FILE!="") $readmemh(INIT_FILE,mem); end
  always_comb begin
    scalar_rdata = mem[scalar_addr];
    for(i=0;i<NUM_LANES;i++) lane_rdata[i]=mem[lane_addr[i]];
  end
  always_ff @(posedge clk) begin
    if(scalar_we) mem[scalar_addr] <= scalar_wdata;
    for(i=0;i<NUM_LANES;i++) if(lane_we[i]) mem[lane_addr[i]] <= lane_wdata[i];
  end
endmodule
