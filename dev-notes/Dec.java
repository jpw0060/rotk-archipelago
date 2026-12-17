import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.Function;

public class Dec extends GhidraScript {
    public void run() throws Exception {
        currentProgram.getProgramContext().setValue(currentProgram.getRegister("gp"), toAddr("0x110000"), toAddr("0x2fe07f"), java.math.BigInteger.valueOf(0x2920f0L));
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        for (String s : getScriptArgs()) {
            Function f = getFunctionContaining(toAddr(s));
            if (f == null) { ghidra.program.model.address.Address a = toAddr(s); while (getInstructionAt(a) != null && !getInstructionAt(a.subtract(4)).getMnemonicString().equals("nop")) a = a.subtract(4); disassemble(a); f = createFunction(a, null); if (f == null) f = getFunctionContaining(toAddr(s)); if (f == null) { println("NOFUNC " + s); continue; } }
            StringBuilder b = new StringBuilder("=== " + s + " in " + f.getName() + " callers:");
            for (Function c : f.getCallingFunctions(monitor)) b.append(" " + c.getName());
            b.append("\n" + di.decompileFunction(f, 60, monitor).getDecompiledFunction().getC());
            System.out.println(b);
        }
    }
}
