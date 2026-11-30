// Ghidra headless script for address-anchored inspection of a raw 8051 image.
// Usage: postScript this script with one output text-file argument.
// @category OpenJ7

import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;

import java.io.BufferedWriter;
import java.io.FileOutputStream;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;

public class GhidraDump8051 extends GhidraScript {
	@Override
	protected void run() throws Exception {
		String[] args = getScriptArgs();
		if (args.length != 1) {
			throw new IllegalArgumentException("Expected one output listing path");
		}

		Address start = currentProgram.getMinAddress();
		DisassembleCommand command = new DisassembleCommand(start, null, true);
		if (!command.applyTo(currentProgram, monitor)) {
			throw new IllegalStateException("Disassembly command failed at reset vector");
		}

		try (BufferedWriter writer = new BufferedWriter(new OutputStreamWriter(
				new FileOutputStream(args[0]), StandardCharsets.UTF_8))) {
			InstructionIterator iterator = currentProgram.getListing()
				.getInstructions(start, true);
			while (iterator.hasNext()) {
				Instruction instruction = iterator.next();
				writer.write(instruction.getAddress().toString());
				writer.write(": ");
				writer.write(instruction.toString());
				writer.newLine();
			}
		}
	}
}
