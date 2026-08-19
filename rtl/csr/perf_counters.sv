module vegacore_perf_counters #(
  parameter int NUM_LANES=8
) (
  input logic clk,input logic rst_n,
  input logic issue,
  input logic is_vector,input logic is_branch,input logic is_mem,
  input logic [$clog2(NUM_LANES+1)-1:0] active_lane_count,
  input logic is_vector_compute,
  input logic [4:0] csr_index,
  input logic csr_we,input logic [31:0] csr_wdata,
  output logic [31:0] csr_rdata
);
  logic [31:0] cycles,retired,vector_insts,scalar_insts,branches,mem_ops,scheduler_issues,active_lane_ops;
  logic [31:0] user [0:7]; integer i;
  always_ff @(posedge clk or negedge rst_n) begin
    if(!rst_n) begin
      cycles<=0;retired<=0;vector_insts<=0;scalar_insts<=0;branches<=0;mem_ops<=0;scheduler_issues<=0;active_lane_ops<=0;
      for(i=0;i<8;i++) user[i]<=0;
    end else begin
      if(issue) begin
        cycles<=cycles+1; retired<=retired+1; scheduler_issues<=scheduler_issues+1;
        if(is_vector) vector_insts<=vector_insts+1; else scalar_insts<=scalar_insts+1;
        if(is_branch) branches<=branches+1;
        if(is_mem) mem_ops<=mem_ops+1;
        if(is_vector_compute) active_lane_ops<=active_lane_ops+active_lane_count;
      end
      if(csr_we && csr_index>=8 && csr_index<16) user[csr_index-8] <= csr_wdata;
    end
  end
  always_comb begin
    unique case(csr_index)
      0:csr_rdata=cycles;1:csr_rdata=retired;2:csr_rdata=vector_insts;3:csr_rdata=scalar_insts;
      4:csr_rdata=branches;5:csr_rdata=mem_ops;6:csr_rdata=scheduler_issues;7:csr_rdata=active_lane_ops;
      8:csr_rdata=user[0];9:csr_rdata=user[1];10:csr_rdata=user[2];11:csr_rdata=user[3];
      12:csr_rdata=user[4];13:csr_rdata=user[5];14:csr_rdata=user[6];15:csr_rdata=user[7];
      default:csr_rdata=32'd0;
    endcase
  end
endmodule
