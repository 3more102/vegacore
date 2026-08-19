module vegacore_mask_unit #(
  parameter int NUM_LANES = 8
) (
  input  logic [5:0] opcode,
  input  logic [31:0] a [NUM_LANES],
  input  logic [31:0] b [NUM_LANES],
  input  logic [$clog2(NUM_LANES+1)-1:0] vl,
  output logic [NUM_LANES-1:0] compare_mask
);
  import vegacore_pkg::*;
  integer i;
  always_comb begin
    compare_mask='0;
    for (i=0;i<NUM_LANES;i++) begin
      if (i < vl) begin
        unique case(opcode)
          OP_VCMPGT: compare_mask[i] = ($signed(a[i]) > $signed(b[i]));
          OP_VCMPLT: compare_mask[i] = ($signed(a[i]) < $signed(b[i]));
          OP_VCMPEQ: compare_mask[i] = (a[i] == b[i]);
          default:   compare_mask[i] = 1'b0;
        endcase
      end
    end
  end
endmodule
