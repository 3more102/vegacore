module vegacore_instruction_memory #(
  parameter int WORDS=4096,
  parameter string INIT_FILE=""
) (
  input logic [$clog2(WORDS)-1:0] addr,
  output logic [31:0] rdata
);
  logic [31:0] mem [0:WORDS-1];
  initial begin
    if(INIT_FILE!="") $readmemh(INIT_FILE,mem);
  end
  always_comb begin
    if(addr<WORDS) rdata=mem[addr]; else rdata=32'd0;
  end
endmodule
