module vegacore_reduction_unit #(
  parameter int NUM_LANES = 8
) (
  input logic [5:0] opcode,
  input logic [31:0] data [NUM_LANES],
  input logic [NUM_LANES-1:0] active,
  output logic [31:0] result
);
  import vegacore_pkg::*;
  integer i; logic seen;
  always_comb begin
    result=32'd0; seen=1'b0;
    for(i=0;i<NUM_LANES;i++) begin
      if(active[i]) begin
        if(!seen) begin result=data[i]; seen=1'b1; end
        else begin
          unique case(opcode)
            OP_VREDSUM: result = result + data[i];
            OP_VREDMIN: result = ($signed(result)<$signed(data[i])) ? result : data[i];
            OP_VREDMAX: result = ($signed(result)>$signed(data[i])) ? result : data[i];
            default: result=result;
          endcase
        end
      end
    end
    if(!seen) result=32'd0;
  end
endmodule
