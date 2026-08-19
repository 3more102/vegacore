module vegacore_core #(
  parameter int NUM_LANES=8,
  parameter int NUM_VREGS=16,
  parameter int NUM_CONTEXTS=4,
  parameter int ACTIVE_CONTEXTS=1,
  parameter int IMEM_WORDS=4096,
  parameter int DMEM_WORDS=4096,
  parameter string IMEM_INIT="",
  parameter string DMEM_INIT=""
) (
  input logic clk,
  input logic rst_n,
  output logic done,
  output logic [31:0] debug_pc,
  output logic [$clog2(NUM_CONTEXTS)-1:0] debug_context
);
  import vegacore_pkg::*;
  localparam int CW=$clog2(NUM_CONTEXTS);
  localparam int VW=$clog2(NUM_LANES+1);
  localparam int IAW=$clog2(IMEM_WORDS);
  localparam int DAW=$clog2(DMEM_WORDS);

  logic [31:0] pc_q [0:NUM_CONTEXTS-1];
  logic [31:0] sreg_q [0:NUM_CONTEXTS-1][0:31];
  logic [31:0] vreg_q [0:NUM_CONTEXTS-1][0:NUM_VREGS-1][0:NUM_LANES-1];
  logic [NUM_LANES-1:0] mask_q [0:NUM_CONTEXTS-1];
  logic [VW-1:0] vl_q [0:NUM_CONTEXTS-1];
  logic [NUM_CONTEXTS-1:0] halted_q;
  logic [NUM_CONTEXTS-1:0] ready;

  logic sched_valid, issue_accepted;
  logic [CW-1:0] selected;
  logic [31:0] instruction;
  logic [5:0] opcode;
  logic [4:0] rd,rs1,rs2;
  logic signed [31:0] imm11,imm16;
  logic [25:0] target26;

  logic [31:0] scalar_a,scalar_b,scalar_y;
  logic [31:0] vec_a [NUM_LANES], vec_b [NUM_LANES], vec_acc [NUM_LANES], vec_y [NUM_LANES];
  logic [31:0] cmp_a [NUM_LANES], cmp_b [NUM_LANES];
  logic [31:0] scalar_addr_full;
  logic [31:0] lane_addr_full [NUM_LANES];
  logic [NUM_LANES-1:0] active_pred,active_vl,compare_mask;
  logic [31:0] reduction_result;

  logic scalar_we;
  logic [DAW-1:0] scalar_addr;
  logic [31:0] scalar_wdata,scalar_rdata;
  logic [NUM_LANES-1:0] lane_we;
  logic [DAW-1:0] lane_addr [NUM_LANES];
  logic [31:0] lane_wdata [NUM_LANES],lane_rdata [NUM_LANES];

  logic is_vector,is_branch,is_mem,is_vector_compute,is_predicated_compute;
  logic [VW-1:0] active_lane_count;
  logic [4:0] csr_index;
  logic csr_we;
  logic [31:0] csr_wdata,csr_rdata;

  integer c,r,v,l; integer count_tmp;

  initial begin
    if(NUM_LANES<1 || NUM_LANES>32) $error("NUM_LANES must be 1..32");
    if(NUM_VREGS!=16 && NUM_VREGS!=32) $error("NUM_VREGS must be 16 or 32");
    if(ACTIVE_CONTEXTS<1 || ACTIVE_CONTEXTS>NUM_CONTEXTS) $error("ACTIVE_CONTEXTS out of range");
  end

  always_comb begin
    for(c=0;c<NUM_CONTEXTS;c++) ready[c] = (c<ACTIVE_CONTEXTS) && !halted_q[c];
    done = (ready=='0);
  end

  vegacore_rr_scheduler #(.NUM_CONTEXTS(NUM_CONTEXTS)) u_sched(
    .clk(clk),.rst_n(rst_n),.ready(ready),.issue_accepted(issue_accepted),.valid(sched_valid),.selected(selected));

  vegacore_instruction_memory #(.WORDS(IMEM_WORDS),.INIT_FILE(IMEM_INIT)) u_imem(
    .addr(pc_q[selected][IAW-1:0]),.rdata(instruction));

  vegacore_decoder u_dec(.instruction(instruction),.opcode(opcode),.rd(rd),.rs1(rs1),.rs2(rs2),.imm11(imm11),.imm16(imm16),.target26(target26));

  always_comb begin
    scalar_a=sreg_q[selected][rs1]; scalar_b=sreg_q[selected][rs2];
  end
  vegacore_scalar_alu u_salu(.opcode(opcode),.a(scalar_a),.b(scalar_b),.y(scalar_y));

  always_comb begin
    for(l=0;l<NUM_LANES;l++) begin
      vec_a[l] = (rs1<NUM_VREGS) ? vreg_q[selected][rs1][l] : 32'd0;
      vec_b[l] = (rs2<NUM_VREGS) ? vreg_q[selected][rs2][l] : 32'd0;
      vec_acc[l] = (rd<NUM_VREGS) ? vreg_q[selected][rd][l] : 32'd0;
      cmp_a[l] = (rd<NUM_VREGS) ? vreg_q[selected][rd][l] : 32'd0;
      cmp_b[l] = (rs1<NUM_VREGS) ? vreg_q[selected][rs1][l] : 32'd0;
      active_vl[l] = (l < vl_q[selected]);
      active_pred[l] = active_vl[l] & mask_q[selected][l];
    end
  end
  vegacore_vector_alu #(.NUM_LANES(NUM_LANES)) u_valu(
    .opcode(opcode),.a(vec_a),.b(vec_b),.scalar(sreg_q[selected][rs2]),.acc(vec_acc),.y(vec_y));
  vegacore_mask_unit #(.NUM_LANES(NUM_LANES)) u_mask(
    .opcode(opcode),.a(cmp_a),.b(cmp_b),.vl(vl_q[selected]),.compare_mask(compare_mask));
  vegacore_reduction_unit #(.NUM_LANES(NUM_LANES)) u_red(
    .opcode(opcode),.data(vec_a),.active(active_vl),.result(reduction_result));

  always_comb begin
    scalar_we=1'b0; scalar_addr='0; scalar_addr_full=32'd0; scalar_wdata=32'd0; lane_we='0;
    for(l=0;l<NUM_LANES;l++) begin lane_addr[l]='0; lane_addr_full[l]=32'd0; lane_wdata[l]=32'd0; end
    if(sched_valid) begin
      if(opcode==OP_LD || opcode==OP_ST) begin
        scalar_addr_full = sreg_q[selected][rs1] + imm11;
        scalar_addr = scalar_addr_full[DAW-1:0];
        scalar_wdata = sreg_q[selected][rd];
        scalar_we = (opcode==OP_ST);
      end
      if(opcode==OP_VLD || opcode==OP_VST || opcode==OP_VLDS || opcode==OP_VSTS) begin
        for(l=0;l<NUM_LANES;l++) begin
          if(opcode==OP_VLDS || opcode==OP_VSTS)
            lane_addr_full[l]=sreg_q[selected][rs1] + l*sreg_q[selected][rs2];
          else lane_addr_full[l]=sreg_q[selected][rs1] + l;
          lane_addr[l]=lane_addr_full[l][DAW-1:0];
          lane_wdata[l]=(rd<NUM_VREGS)?vreg_q[selected][rd][l]:32'd0;
          lane_we[l]=active_pred[l] && (opcode==OP_VST || opcode==OP_VSTS);
        end
      end
    end
  end

  vegacore_data_scratchpad #(.WORDS(DMEM_WORDS),.NUM_LANES(NUM_LANES),.INIT_FILE(DMEM_INIT)) u_dmem(
    .clk(clk),.scalar_we(scalar_we),.scalar_addr(scalar_addr),.scalar_wdata(scalar_wdata),.scalar_rdata(scalar_rdata),
    .lane_we(lane_we),.lane_addr(lane_addr),.lane_wdata(lane_wdata),.lane_rdata(lane_rdata));

  always_comb begin
    is_vector = (opcode>=OP_VLD && opcode<=OP_VSETMASK) || (opcode>=OP_VMAC && opcode<=OP_VMAXU);
    is_branch = (opcode==OP_BEQ)||(opcode==OP_BNE)||(opcode==OP_JUMP);
    is_mem = (opcode==OP_LD)||(opcode==OP_ST)||(opcode==OP_VLD)||(opcode==OP_VST)||(opcode==OP_VLDS)||(opcode==OP_VSTS);
    is_vector_compute = is_vector && !(opcode==OP_VLD || opcode==OP_VST || opcode==OP_VLDS || opcode==OP_VSTS || opcode==OP_VSETMASK || opcode==OP_VMASKNOT || opcode==OP_VSETVL);
    is_predicated_compute = (opcode>=OP_VADD && opcode<=OP_VSHR) || opcode==OP_VSADD || opcode==OP_VSMUL || opcode==OP_VBROADCAST || opcode==OP_VMAC || (opcode>=OP_VSATADD && opcode<=OP_VMAXU);
    count_tmp=0;
    for(l=0;l<NUM_LANES;l++) begin
      if(is_predicated_compute ? active_pred[l] : active_vl[l]) count_tmp=count_tmp+1;
    end
    active_lane_count=count_tmp[VW-1:0];
    csr_index=instruction[4:0]; csr_we=sched_valid && opcode==OP_CSRWRITE; csr_wdata=sreg_q[selected][rd];
  end

  vegacore_perf_counters #(.NUM_LANES(NUM_LANES)) u_csr(
    .clk(clk),.rst_n(rst_n),.issue(sched_valid),.is_vector(is_vector),.is_branch(is_branch),.is_mem(is_mem),
    .active_lane_count(active_lane_count),.is_vector_compute(is_vector_compute),.csr_index(csr_index),.csr_we(csr_we),.csr_wdata(csr_wdata),.csr_rdata(csr_rdata));

  assign issue_accepted=sched_valid;
  assign debug_pc=pc_q[selected];
  assign debug_context=selected;

  always_ff @(posedge clk or negedge rst_n) begin
    if(!rst_n) begin
      halted_q<='0;
      for(c=0;c<NUM_CONTEXTS;c++) begin
        pc_q[c]<=32'd0; mask_q[c]<={NUM_LANES{1'b1}}; vl_q[c]<=NUM_LANES;
        if(c>=ACTIVE_CONTEXTS) halted_q[c]<=1'b1;
        for(r=0;r<32;r++) sreg_q[c][r]<=32'd0;
        for(v=0;v<NUM_VREGS;v++) for(l=0;l<NUM_LANES;l++) vreg_q[c][v][l]<=32'd0;
      end
    end else if(sched_valid) begin
      pc_q[selected] <= pc_q[selected] + 1;
      sreg_q[selected][0] <= 32'd0;
      unique case(opcode)
        OP_NOP: ;
        OP_HALT: halted_q[selected] <= 1'b1;
        OP_MOVI: if(rd!=0) sreg_q[selected][rd] <= imm16;
        OP_ADD,OP_SUB,OP_MUL,OP_AND,OP_OR,OP_XOR,OP_SHL,OP_SHR,OP_SLT,OP_SLTU:
          if(rd!=0) sreg_q[selected][rd] <= scalar_y;
        OP_ADDI: if(rd!=0) sreg_q[selected][rd] <= sreg_q[selected][rs1] + imm11;
        OP_LD: if(rd!=0) sreg_q[selected][rd] <= scalar_rdata;
        OP_ST: ;
        OP_BEQ: if(sreg_q[selected][rd]==sreg_q[selected][rs1]) pc_q[selected] <= pc_q[selected] + 1 + imm16;
        OP_BNE: if(sreg_q[selected][rd]!=sreg_q[selected][rs1]) pc_q[selected] <= pc_q[selected] + 1 + imm16;
        OP_JUMP: pc_q[selected] <= {6'd0,target26};
        OP_VLD,OP_VLDS: begin
          if(rd<NUM_VREGS) for(l=0;l<NUM_LANES;l++) if(active_pred[l]) vreg_q[selected][rd][l] <= lane_rdata[l];
        end
        OP_VST,OP_VSTS: ;
        OP_VADD,OP_VSUB,OP_VMUL,OP_VMIN,OP_VMAX,OP_VAND,OP_VOR,OP_VXOR,OP_VSHL,OP_VSHR,OP_VSADD,OP_VSMUL,OP_VBROADCAST,OP_VMAC,OP_VSATADD,OP_VSATSUB,OP_VMINU,OP_VMAXU: begin
          if(rd<NUM_VREGS) for(l=0;l<NUM_LANES;l++) if(active_pred[l]) vreg_q[selected][rd][l] <= vec_y[l];
        end
        OP_VCMPGT,OP_VCMPLT,OP_VCMPEQ: mask_q[selected] <= compare_mask;
        OP_VREDSUM,OP_VREDMIN,OP_VREDMAX: if(rd!=0) sreg_q[selected][rd] <= reduction_result;
        OP_VSETMASK: mask_q[selected] <= sreg_q[selected][rd][NUM_LANES-1:0];
        OP_VMASKNOT: begin
          for(l=0;l<NUM_LANES;l++) mask_q[selected][l] <= (l<vl_q[selected]) ? ~mask_q[selected][l] : 1'b0;
        end
        OP_VSETVL: begin
          if(sreg_q[selected][rd] > NUM_LANES) vl_q[selected] <= NUM_LANES;
          else vl_q[selected] <= sreg_q[selected][rd][VW-1:0];
        end
        OP_CSRREAD: if(rd!=0) sreg_q[selected][rd] <= csr_rdata;
        OP_CSRWRITE: ;
        default: halted_q[selected] <= 1'b1;
      endcase
      sreg_q[selected][0] <= 32'd0;
    end
  end
endmodule
