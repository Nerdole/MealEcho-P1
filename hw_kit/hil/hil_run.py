"""Hote HIL : fait tourner l'environnement relay6 sur l'ordinateur et envoie chaque observation au controleur (carte ou emulation).
Usage : python hw_kit/hil/hil_run.py --bundle DIR --port /dev/ttyACM0      (carte reelle, ST-Link VCP)
        python hw_kit/hil/hil_run.py --bundle DIR --elf hil.elf --emulate   (emulation Unicorn du firmware complet, UART factice)
Le mode --emulate ne prouve PAS que les registres de la carte sont corrects ; il teste le protocole et la logique."""
import sys, os, json, argparse, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT)
from orphan.backends.relay6_env import relay6_env
class Serial:
    def __init__(s, port): import serial; s.p = serial.Serial(port, 115200, timeout=2)
    def write(s, b): s.p.write(bytes(b))
    def read(s, n): d = s.p.read(n); assert len(d) == n, "timeout carte"; return d
class Emu:
    """Firmware complet dans Unicorn ; USART2 factice (SR/DR) ; CYCCNT = nombre d'instructions executees (PAS des cycles)."""
    def __init__(s, elf):
        from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_HOOK_CODE
        from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP
        from elftools.elf.elffile import ELFFile
        s.uc = uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS); s.inq = []; s.outq = bytearray(); s.n = 0; s.PC = UC_ARM_REG_PC
        uc.mem_map(0x08000000, 0x20000); uc.mem_map(0x20000000, 0x20000); uc.mem_map(0x40000000, 0x100000); uc.mem_map(0xE0000000, 0x10000)
        e = ELFFile(open(elf, "rb"))
        for g in e.iter_segments():
            if g["p_type"] == "PT_LOAD" and g["p_filesz"]: uc.mem_write(g["p_paddr"] if g["p_paddr"] >= 0x08000000 else g["p_vaddr"], g.data())
        vt = bytes(uc.mem_read(0x08000000, 8)); sp = int.from_bytes(vt[:4], "little"); pc = int.from_bytes(vt[4:], "little")
        uc.reg_write(UC_ARM_REG_SP, sp); s.pc = pc; SR, DR, CYC = 0x40004400, 0x40004404, 0xE0001004
        s.idle = 0
        def rd(uc_, acc, addr, size, val, ud):
            if addr == SR:
                uc_.mem_write(SR, (((1 << 5) if s.inq else 0) | (1 << 7)).to_bytes(4, "little"))
                if s.inq: s.idle = 0
                else:
                    s.idle += 1
                    if s.idle >= 3: s.starve = True; uc_.emu_stop()
            if addr == DR and s.inq: uc_.mem_write(DR, s.inq.pop(0).to_bytes(4, "little"))
            if addr == CYC: uc_.mem_write(CYC, s.n.to_bytes(4, "little"))
        def wr(uc_, acc, addr, size, val, ud):
            if addr == DR: s.outq.append(val & 255); s.idle = 0
        uc.hook_add(UC_HOOK_MEM_READ, rd); uc.hook_add(UC_HOOK_MEM_WRITE, wr); uc.hook_add(UC_HOOK_CODE, lambda *a: setattr(s, "n", s.n + 1))
        s.starve = False; s.started = False
    def _run(s):
        s.starve = False; s.idle = 0; start = s.uc.reg_read(s.PC) if s.started else s.pc; s.started = True
        s.uc.emu_start(start | 1, 0xFFFFFFF0, count=200000)
    def write(s, b): s.inq.extend(b); s._run()
    def read(s, n):
        assert len(s.outq) >= n, "emulation : reponse incomplete"; d = bytes(s.outq[:n]); del s.outq[:n]; return d
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bundle", required=True); ap.add_argument("--port"); ap.add_argument("--elf"); ap.add_argument("--emulate", action="store_true")
    ap.add_argument("--max-steps", type=int, default=60); ap.add_argument("--perturb", type=float, default=0.0, help="proba d'une observation corrompue (hors table) par pas")
    a = ap.parse_args(); import random; rng = random.Random(0)
    ctrl = json.load(open(os.path.join(a.bundle, "controller.json"))); cert = json.load(open(os.path.join(a.bundle, "certificate.json")))
    assert cert["env"]["backend"] == "relay6"; env, _ = relay6_env(cert["env"]["seed"]); idx = {tuple(o): i for i, o in enumerate(ctrl["obs"])}
    ns, no = ctrl["n_states"], len(ctrl["obs"]); T = Emu(a.elf) if a.emulate else Serial(a.port)
    T.write(b"I"); hello = T.read(12 + 2); assert hello[:12] == b"ORPHANE-HIL1" and hello[12] == ns and hello[13] == no, "identification inattendue %r" % hello
    sw_state = ctrl["initial_state"]; rows = []; mism = 0; cycles = []; outdom = 0; unknown_obs = 0
    for st0 in env.starts:
        T.write(b"R"); assert T.read(1) == b"K"; sw_state = ctrl["initial_state"]; x = st0; steps = 0; res = "ECHEC (pas max)"
        for _ in range(a.max_steps):
            o = env.out(x)
            if env.is_goal(o): res = "BUT"; break
            if env.is_bad(o): res = "MAUVAIS"; break
            i = idx.get(tuple(o), 255)
            if i == 255: unknown_obs += 1
            send = 255 if (rng.random() < a.perturb) else i; outdom += (send == 255)
            T.write(bytes([ord("S"), send])); r = T.read(6); cmd, stt = r[0], r[1]; cyc = int.from_bytes(r[2:], "little")
            if send != 255:
                exp = ctrl["cmd"][sw_state][send]; sw_state = ctrl["nxt"][sw_state][send]
                if cmd != exp or stt != sw_state: mism += 1
            else:
                if cmd != 0 or stt != sw_state: mism += 1
            cycles.append(cyc); x = env.delta(x, cmd); steps += 1
        rows.append((st0, res, steps))
    ok = sum(r[1] == "BUT" for r in rows)
    print("Controleur %s : %d etats, %d observations ; environnement relay6 graine %s" % (cert["name"], ns, no, cert["env"]["seed"]))
    for st0, res, steps in rows: print("  depart %s -> %s en %d pas" % (st0, res, steps))
    print("Departs atteignant le but : %d/%d | ecarts carte/reference logicielle : %d | observations hors table envoyees : %d (commande 0, etat inchange)" % (ok, len(rows), mism, outdom))
    unit = "instructions emulees (PAS des cycles)" if a.emulate else "cycles DWT"
    print("Temps par pas (%s) : min %d, median %d, max %d" % (unit, min(cycles), statistics.median(cycles), max(cycles)))
    sys.exit(0 if (mism == 0 and ok == len(rows)) else 1)
main()
