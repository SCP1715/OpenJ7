// Export a reviewed 8051 code range from a Ghidra program for analysis.
// This tool records reference evidence only; it does not generate OpenJ7 code.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Listing;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class Export8051Range extends GhidraScript {

    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length != 3) {
            throw new IllegalArgumentException(
                "Expected start address, end address, and output path");
        }

        Address start = toAddr(args[0]);
        Address end = toAddr(args[1]);
        if (start == null || end == null || start.compareTo(end) > 0) {
            throw new IllegalArgumentException("Invalid address range");
        }

        if (getInstructionAt(start) == null && !disassemble(start)) {
            throw new IllegalStateException("Could not disassemble range entry");
        }
        if (getFunctionAt(start) == null
            && createFunction(start, "j7esa_reference_int6_entry") == null) {
            throw new IllegalStateException("Could not create entry function");
        }

        AddressSet range = new AddressSet(start, end);
        Listing listing = currentProgram.getListing();
        StringBuilder output = new StringBuilder();
        InstructionIterator instructions = listing.getInstructions(range, true);
        while (instructions.hasNext()) {
            Instruction instruction = instructions.next();
            byte[] bytes = instruction.getBytes();
            output.append(String.format("%04X  ", instruction.getAddress()
                .getOffset()));
            for (int index = 0; index < bytes.length; ++index) {
                output.append(String.format("%02X ", bytes[index] & 0xff));
            }
            output.append("\t").append(instruction.getMnemonicString());
            int operandCount = instruction.getNumOperands();
            if (operandCount > 0) {
                output.append(" ");
                for (int operand = 0; operand < operandCount; ++operand) {
                    if (operand > 0) {
                        output.append(", ");
                    }
                    output.append(instruction.getDefaultOperandRepresentation(operand));
                }
            }
            output.append(System.lineSeparator());
        }

        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) {
                throw new IllegalStateException("Could not initialize decompiler");
            }
            DecompileResults result = decompiler.decompileFunction(
                getFunctionAt(start), 60, monitor);
            if (!result.decompileCompleted()
                || result.getDecompiledFunction() == null) {
                throw new IllegalStateException("Could not decompile entry function");
            }
            output.append(System.lineSeparator());
            output.append("/* Ghidra pseudocode for analysis only. */");
            output.append(System.lineSeparator());
            output.append(result.getDecompiledFunction().getC());
        }
        finally {
            decompiler.dispose();
        }

        Path outputPath = Path.of(args[2]);
        Files.writeString(outputPath, output, StandardCharsets.UTF_8);
        println("Exported " + output.length() + " characters to " + outputPath);
    }
}
