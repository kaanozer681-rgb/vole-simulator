# vole.py - Ana program ve komut satiri islemleri (Rol A)
import sys
from memory import Memory, rol_a_komut_calistir

try:
    from cpu import CPU
    cpu_var = True
except ImportError:
    cpu_var = False


def argumanlari_oku():
    if len(sys.argv) < 2:
        print("Kullanim: python vole.py program.txt [--trace] [--start XY]")
        sys.exit(1)

    dosya = sys.argv[1]
    trace = False
    start_str = "00"

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--trace":
            trace = True
            i += 1
        elif sys.argv[i] == "--start":
            if i + 1 >= len(sys.argv):
                print("HATA: --start icin adres girilmedi.")
                sys.exit(1)
            start_str = sys.argv[i + 1]
            i += 2
        else:
            print("HATA: Bilinmeyen parametre:", sys.argv[i])
            sys.exit(1)

    return dosya, trace, start_str


def final_state_yazdir(sebep, son_pc, registers, mem):
    print("FINAL STATE:")
    print(f"{sebep} at PC={son_pc:02X}")

    satir1 = ""
    satir2 = ""
    for i in range(8):
        satir1 += f"R{i:X}={registers[i]:02X} "
    for i in range(8, 16):
        satir2 += f"R{i:X}={registers[i]:02X} "

    print("Registers:")
    print("  " + satir1.strip())
    print("  " + satir2.strip())

    degisenler = mem.degisen_hucreler()
    print("Modified Memory:")
    if len(degisenler) == 0:
        print("  (none)")
    else:
        for adr, val in degisenler:
            print(f"  [{adr:02X}] = {val:02X}")


def tek_basina_calistir(mem, start_pc, trace):
    # cpu.py henuz eklenmediyse Rol A komutlarini test etmek icin
    registers = [0] * 16
    pc = start_pc % 256
    outputs = []
    traces = []
    adim = 0

    while adim < 1000:
        adim += 1
        mevcut_pc = pc
        b1 = mem.oku(mevcut_pc)
        b2 = mem.oku((mevcut_pc + 1) % 256)
        pc = (mevcut_pc + 2) % 256

        ir_hex = f"{b1:02X}{b2:02X}"
        opcode = b1 // 16
        r = b1 % 16
        xy = b2
        s = b2 % 16
        x = b2 % 16

        if opcode == 12:  # C000 HALT
            if trace:
                traces.append(f"Step {adim}: PC={mevcut_pc:02X} IR={ir_hex} | HALT")
            return outputs, traces, "HALT", mevcut_pc, registers

        if opcode in [1, 2, 3, 13, 14, 15]:
            out_satir, aciklama = rol_a_komut_calistir(opcode, r, xy, s, x, registers, mem)
            if out_satir != None:
                outputs.append(out_satir)
            if trace:
                traces.append(f"Step {adim}: PC={mevcut_pc:02X} IR={ir_hex} | {aciklama}")
        else:
            if trace:
                traces.append(f"Step {adim}: PC={mevcut_pc:02X} IR={ir_hex} | INVALID INSTRUCTION")
            return outputs, traces, "INVALID INSTRUCTION", mevcut_pc, registers

    return outputs, traces, "STEP LIMIT REACHED", pc, registers


def main():
    dosya, trace, start_str = argumanlari_oku()

    mem = Memory()
    if len(start_str) != 2 or not mem.hex_mi(start_str):
        print(f"HATA: Gecersiz --start adresi: '{start_str}'")
        sys.exit(1)

    start_pc = int(start_str, 16)

    hatalar = mem.dosya_yukle(dosya)
    if len(hatalar) > 0:
        print("LOAD ERRORS:")
        for h in hatalar:
            print(" ", h)
        sys.exit(1)

    if cpu_var:
        cpu = CPU(mem, start_pc=start_pc)
        outputs, traces, sebep, son_pc = cpu.run(trace=trace)
        registers = cpu.registers
    else:
        outputs, traces, sebep, son_pc, registers = tek_basina_calistir(mem, start_pc, trace)

    print("OUTPUT:")
    for o in outputs:
        print(o)

    if trace:
        print("TRACE:")
        for t in traces:
            print(t)

    final_state_yazdir(sebep, son_pc, registers, mem)


if __name__ == "__main__":
    main()
