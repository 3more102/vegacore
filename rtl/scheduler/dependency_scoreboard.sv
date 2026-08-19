module vegacore_dependency_scoreboard #(
  parameter int NUM_SREGS = 32,
  parameter int NUM_VREGS = 16
) (
  input  logic clk,
  input  logic rst_n,

  input  logic issue_valid,
  input  logic [NUM_SREGS-1:0] issue_scalar_src,
  input  logic [NUM_SREGS-1:0] issue_scalar_dst,
  input  logic [NUM_VREGS-1:0] issue_vector_src,
  input  logic [NUM_VREGS-1:0] issue_vector_dst,
  output logic issue_ready,
  output logic issue_fire,

  input  logic complete_valid,
  input  logic [NUM_SREGS-1:0] complete_scalar_dst,
  input  logic [NUM_VREGS-1:0] complete_vector_dst,

  output logic [NUM_SREGS-1:0] scalar_busy,
  output logic [NUM_VREGS-1:0] vector_busy
);
  logic [NUM_SREGS-1:0] scalar_busy_q, scalar_busy_eff;
  logic [NUM_VREGS-1:0] vector_busy_q, vector_busy_eff;
  logic [NUM_SREGS-1:0] scalar_dst_effective;

  always_comb begin
    scalar_busy_eff = scalar_busy_q;
    vector_busy_eff = vector_busy_q;
    if (complete_valid) begin
      scalar_busy_eff = scalar_busy_q & ~complete_scalar_dst;
      vector_busy_eff = vector_busy_q & ~complete_vector_dst;
    end

    // R0 is immutable and therefore never participates in destination hazards.
    scalar_dst_effective = issue_scalar_dst;
    scalar_dst_effective[0] = 1'b0;

    issue_ready = ((scalar_busy_eff & (issue_scalar_src | scalar_dst_effective)) == '0) &&
                  ((vector_busy_eff & (issue_vector_src | issue_vector_dst)) == '0);
    issue_fire = issue_valid && issue_ready;
    scalar_busy = scalar_busy_q;
    vector_busy = vector_busy_q;
  end

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      scalar_busy_q <= '0;
      vector_busy_q <= '0;
    end else begin
      scalar_busy_q <= scalar_busy_eff;
      vector_busy_q <= vector_busy_eff;
      if (issue_fire) begin
        scalar_busy_q <= scalar_busy_eff | scalar_dst_effective;
        vector_busy_q <= vector_busy_eff | issue_vector_dst;
      end
      scalar_busy_q[0] <= 1'b0;
    end
  end
endmodule
