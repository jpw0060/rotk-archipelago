import ghidra.app.script.GhidraScript;
public class Gp extends GhidraScript {
    public void run() throws Exception {
        currentProgram.getProgramContext().setValue(currentProgram.getRegister("gp"), toAddr("0x110000"), toAddr("0x2fe07f"), java.math.BigInteger.valueOf(0x2920f0L));
    }
}
