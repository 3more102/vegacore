module vegacore_banked_scratchpad #(
  parameter int WORDS = 4096,
  parameter int NUM_LANES = 8,
  parameter int NUM_BANKS = 8,
  parameter string INIT_FILE = ""
) (
  input  logic clk,
  input  logic rst_n,
  input  logic req_valid,
  output logic req_ready,
  input  logic req_write,
  input  logic [NUM_LANES-1:0] req_active,
  input  logic [$clog2(WORDS)-1:0] req_addr [NUM_LANES],
  input  logic [31:0] req_wdata [NUM_LANES],
  output logic rsp_valid,
  output logic [31:0] rsp_rdata [NUM_LANES],
  output logic [$clog2(NUM_LANES+1)-1:0] service_cycles
);
  localparam int ADDR_W = $clog2(WORDS);
  localparam int BANK_W = (NUM_BANKS <= 1) ? 1 : $clog2(NUM_BANKS);
  localparam int CYCLE_W = $clog2(NUM_LANES+1);

  logic [31:0] mem [0:WORDS-1];
  logic busy_q;
  logic write_q;
  logic [NUM_LANES-1:0] pending_q;
  logic [NUM_LANES-1:0] serve_mask;
  logic [NUM_BANKS-1:0] bank_used;
  logic [ADDR_W-1:0] addr_q [NUM_LANES];
  logic [31:0] wdata_q [NUM_LANES];
  logic [CYCLE_W-1:0] cycles_q;
  integer l;
  integer bank_idx;

  initial begin
    if (NUM_LANES < 1) $error("NUM_LANES must be >= 1");
    if (NUM_BANKS < 1 || NUM_BANKS > NUM_LANES) $error("NUM_BANKS must be 1..NUM_LANES");
    if ((NUM_BANKS & (NUM_BANKS-1)) != 0) $error("NUM_BANKS must be a power of two");
    if (INIT_FILE != "") $readmemh(INIT_FILE, mem);
  end

  assign req_ready = !busy_q;

  always_comb begin
    serve_mask = '0;
    bank_used = '0;
    for (l = 0; l < NUM_LANES; l = l + 1) begin
      if (pending_q[l]) begin
        if (NUM_BANKS == 1) bank_idx = 0;
        else bank_idx = addr_q[l][BANK_W-1:0];
        if (!bank_used[bank_idx]) begin
          serve_mask[l] = 1'b1;
          bank_used[bank_idx] = 1'b1;
        end
      end
    end
  end

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      busy_q <= 1'b0;
      write_q <= 1'b0;
      pending_q <= '0;
      cycles_q <= '0;
      rsp_valid <= 1'b0;
      service_cycles <= '0;
      for (l = 0; l < NUM_LANES; l = l + 1) begin
        addr_q[l] <= '0;
        wdata_q[l] <= '0;
        rsp_rdata[l] <= '0;
      end
    end else begin
      rsp_valid <= 1'b0;

      if (req_valid && req_ready) begin
        write_q <= req_write;
        pending_q <= req_active;
        cycles_q <= '0;
        service_cycles <= '0;
        for (l = 0; l < NUM_LANES; l = l + 1) begin
          addr_q[l] <= req_addr[l];
          wdata_q[l] <= req_wdata[l];
        end
        if (req_active == '0) begin
          busy_q <= 1'b0;
          rsp_valid <= 1'b1;
        end else begin
          busy_q <= 1'b1;
        end
      end else if (busy_q) begin
        cycles_q <= cycles_q + 1'b1;
        for (l = 0; l < NUM_LANES; l = l + 1) begin
          if (serve_mask[l]) begin
            if (write_q) mem[addr_q[l]] <= wdata_q[l];
            else rsp_rdata[l] <= mem[addr_q[l]];
          end
        end
        pending_q <= pending_q & ~serve_mask;
        if ((pending_q & ~serve_mask) == '0) begin
          busy_q <= 1'b0;
          rsp_valid <= 1'b1;
          service_cycles <= cycles_q + 1'b1;
        end
      end
    end
  end
endmodule
