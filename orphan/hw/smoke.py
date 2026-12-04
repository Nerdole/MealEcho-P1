"""Test de fumee SANS materiel (Addendum 45) : execute le firmware dans Unicorn avec des peripheriques factices (FLASH_ACR, DWT).
CYCCNT = nombre d'instructions executees : ce n'est PAS une mesure de cycles. Verifie seulement que le harnais s'execute et remplit la structure.
usage: python -m orphan.hw.smoke KITDIR OUT.bin"""
import sys, json, struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP
kit = sys.argv[1]; out = sys.argv[2]; sel = json.load(open(f"{kit}/selection.json")); lay = sel["layout"]; elf = ELFFile(open(f"{kit}/firmware.elf", "rb"))
uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS); uc.mem_map(0x08000000, 0x80000); uc.mem_map(0x20000000, 0x20000); uc.mem_map(0x40023000, 0x1000); uc.mem_map(0xE0001000, 0x1000); uc.mem_map(0xE000E000, 0x2000)
for seg in elf.iter_segments():
    if seg["p_type"] == "PT_LOAD" and seg["p_filesz"]: uc.mem_write(seg["p_paddr"], seg.data())
vec = uc.mem_read(0x08000000, 8); sp, pc = struct.unpack("<II", bytes(vec)); uc.reg_write(UC_ARM_REG_SP, sp)
n = [0]; uc.hook_add(UC_HOOK_CODE, lambda u, a, s, d: n.__setitem__(0, n[0] + 1))
uc.hook_add(UC_HOOK_MEM_READ, lambda u, t, a, s, v, d: u.mem_write(0xE0001004, struct.pack("<I", n[0] & 0xFFFFFFFF)), begin=0xE0001004, end=0xE0001008)
addr = lay["results_symbol_addr"]; done_off = 5 * 4
def run():
    uc.emu_start(pc | 1, 0, count=400_000_000)
try: run()
except Exception as e: pass
buf = bytes(uc.mem_read(addr, lay["results_size_bytes"])); open(out, "wb").write(buf); print("instructions", n[0], "done", struct.unpack_from("<I", buf, done_off)[0])
