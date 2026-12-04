"""Compilation Thumb (Cortex-M4) + execution emulee Unicorn."""
import os, subprocess, hashlib, re
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
CFLAGS = ["--target=thumbv7em-none-eabi", "-mcpu=cortex-m4", "-mthumb", "-Os", "-ffreestanding", "-fno-builtin", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-Wall", "-Wextra", "-Werror"]
def build(src, name, wd, timeout=None):
    c = os.path.join(wd, name + ".c"); o = os.path.join(wd, name + ".o"); e = os.path.join(wd, name + ".elf"); open(c, "w").write(src)
    r = subprocess.run(["clang", *CFLAGS, "-c", c, "-o", o], capture_output=True, text=True, timeout=timeout)
    if r.returncode: return None, r.stderr
    r = subprocess.run(["ld.lld", "-Ttext=0x08000000", "-Tdata=0x20000000", "-e", f"{name}_step", o, "-o", e], capture_output=True, text=True, timeout=timeout)
    return (None, r.stderr) if r.returncode else ((o, e), "")
def sha_file(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def sizes(obj):
    r = subprocess.run(["llvm-size", "-A", obj], capture_output=True, text=True).stdout; d = {}
    for ln in r.splitlines():
        m = re.match(r"(\.\S+)\s+(\d+)\s+(\d+)", ln)
        if m: d[m.group(1)] = int(m.group(2))
    return d
def disasm_flags(elf, name):
    t = subprocess.run(["llvm-objdump", "-d", "--disassemble-symbols=" + f"{name}_step", "--mcpu=cortex-m4", elf], capture_output=True, text=True).stdout
    return dict(has_call=bool(re.search(r"\bblx?\b", t)), has_vfp=bool(re.search(r"\bv(ldr|str|add|sub|mul|mov|cmp|cvt|div|sqrt|abs|neg)\w*\b", t)))
def undefined_symbols(elf):
    t = subprocess.run(["llvm-readelf", "-s", elf], capture_output=True, text=True).stdout
    return [ln for ln in t.splitlines() if " UND " in ln and not re.search(r"\bNOTYPE\b.*\bLOCAL\b.*\bUND\b\s*$", ln) and ln.split()[-1]]
class Target:
    """Charge l'ELF lie dans un Cortex-M4 emule ; step(state, obs) -> (cmd, nouvel etat, nb d'instructions)."""
    def __init__(self, elf_path, name):
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS); uc = self.uc; elf = ELFFile(open(elf_path, "rb"))
        uc.mem_map(0x08000000, 0x20000); uc.mem_map(0x20000000, 0x20000)
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD" and seg["p_filesz"] and seg["p_vaddr"] >= 0x08000000: uc.mem_write(seg["p_vaddr"], seg.data())
        sy = {s.name: s["st_value"] for s in elf.get_section_by_name(".symtab").iter_symbols()}
        self.step_addr = sy[f"{name}_step"]; self.init_addr = sy[f"{name}_initial"]; self.sp = 0x20010000; self.state_addr = 0x20008000; self.ret = 0x08018000; self.n = 0
        uc.hook_add(UC_HOOK_CODE, self._h)
    def _h(self, uc, addr, size, ud): self.n += 1
    def _call(self, addr, r0, r1=0):
        uc = self.uc; uc.reg_write(UC_ARM_REG_R0, r0); uc.reg_write(UC_ARM_REG_R1, r1); uc.reg_write(UC_ARM_REG_SP, self.sp); uc.reg_write(UC_ARM_REG_LR, self.ret | 1); self.n = 0
        uc.emu_start(addr | 1, self.ret, count=10000); return uc.reg_read(UC_ARM_REG_R0), self.n
    def initial(self): return self._call(self.init_addr, 0)[0]
    def step(self, state, obs):
        self.uc.mem_write(self.state_addr, int(state).to_bytes(4, "little")); c, n = self._call(self.step_addr, self.state_addr, obs)
        return c, int.from_bytes(self.uc.mem_read(self.state_addr, 4), "little"), n
