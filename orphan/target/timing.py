"""Modele de cycles Cortex-M4 (borne superieure statique sur le CFG de *_step). Voir Addendum 32."""
import re, subprocess
P_REFILL = 3
ALU = re.compile(r"^(movs?|movw|movt|mvns?|adds?|subs?|rsbs?|adcs?|sbcs?|cmp|cmn|tst|teq|ands?|orrs?|eors?|bics?|lsls?|lsrs?|asrs?|rors?|uxt[bh]|sxt[bh]|nop|mul|muls|ubfx|sbfx|bfi|bfc|clz|rev\w*|it\w*|adr|neg|negs)(\.w|\.n)?$")
LD = re.compile(r"^ldr(b|h|sb|sh)?(\.w|\.n)?$"); ST = re.compile(r"^str(b|h)?(\.w|\.n)?$")
COND = {"eq", "ne", "cs", "hs", "cc", "lo", "mi", "pl", "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le"}
class Unknown(Exception): pass
def parse(elf, sym):
    t = subprocess.run(["llvm-objdump", "-d", "--no-show-raw-insn", "--disassemble-symbols=" + sym, "--mcpu=cortex-m4", elf], capture_output=True, text=True).stdout
    ins = {}; order = []
    for ln in t.splitlines():
        m = re.match(r"\s*([0-9a-f]+):\s+(.*)", ln)
        if not m: continue
        a = int(m.group(1), 16); txt = m.group(2).split("@")[0].strip(); mn = txt.split()[0].lower(); ops = txt[len(txt.split()[0]):].strip(); ins.append if False else None
        ins[a] = dict(mn=mn, ops=ops, txt=txt); order.append(a)
    for i, a in enumerate(order): ins[a]["size"] = (order[i + 1] - a) if i + 1 < len(order) else None
    return ins, order
def _size(mn, txt, raw_next, a):
    return None
def classify(mn):
    base = mn
    if base in ("bx",): return "bx"
    if base in ("mla", "mls", "smull", "umull", "smlal", "umlal"): return "mul"   # extension A32b : cout conservateur 2
    for c in COND:
        if base == "bx" + c: return "bxcc"
        if base.endswith(c) and (LD.match(base[: -len(c)]) or ST.match(base[: -len(c)])): return "ld" if LD.match(base[: -len(c)]) else "st"
    if re.match(r"^push(\.w|\.n)?$", base): return "push"
    if re.match(r"^pop(\.w|\.n)?$", base): return "pop"
    if base in ("b", "b.n", "b.w"): return "b"
    if re.match(r"^b(%s)(\.n|\.w)?$" % "|".join(COND), base): return "bcc"
    if LD.match(base): return "ld"
    if ST.match(base): return "st"
    if ALU.match(base): return "alu"
    for c in COND:   # forme predicatee (extension A32b, declaree) : cout d'une instruction ALU, executee ou non
        if base.endswith(c) and ALU.match(base[: -len(c)]): return "alu"
    raise Unknown(mn)
def target(ops):
    m = re.match(r"0x([0-9a-f]+)", ops); return int(m.group(1), 16) if m else None
def model(elf, sym, W=0):
    """-> dict(bound, cost_of_path(list of executed addrs) fn data). Leve Unknown, ValueError (boucle)."""
    ins, order = parse(elf, sym)
    # taille de la derniere instruction : bx lr / b => 2 ou 4 ; on la deduit de la section : on prend 2 si mnemonique .n/bx sinon 4 si .w/movw/movt/ldr.w...
    for a in order:
        if ins[a]["size"] is None: ins[a]["size"] = 2 if ins[a]["mn"] in ("bx",) else 4
    for a in order: ins[a]["cls"] = classify(ins[a]["mn"]); ins[a]["nreg"] = len(re.findall(r"\b(?:r\d+|lr|pc|sp)\b", ins[a]["ops"])); ins[a]["tgt"] = target(ins[a]["ops"]) if ins[a]["cls"] in ("b", "bcc") else None
    def cost(i, taken): 
        if i["cls"] == "push": return 1 + i["nreg"]
        if i["cls"] == "pop": return 1 + i["nreg"] + (P_REFILL if re.search(r"\bpc\b", i["ops"]) else 0)
        if i["cls"] == "bxcc": return (1 + P_REFILL) if taken else 1
        return {"mul": 2, "alu": 1, "ld": 3, "st": 2, "bx": 1 + P_REFILL, "b": 1 + P_REFILL, "bcc": (1 + P_REFILL) if taken else 1}[i["cls"]]
    def datacost(i): return W if i["cls"] == "ld" else 0   # tous les acces de donnees sont en flash/rodata ou en RAM d'etat : pessimiste -> flash
    def path_cost(addrs):
        c = 0; nbytes = 0
        for k, a in enumerate(addrs):
            i = ins[a]; nxt = addrs[k + 1] if k + 1 < len(addrs) else None; taken = (nxt is None and i["cls"] == "bxcc") or (nxt is not None and nxt != a + i["size"])
            c += cost(i, taken) + datacost(i) + (W if i["cls"] == "st" else 0) * 0; nbytes += i["size"]
        return c + W * ((nbytes + 3) // 4)
    # plus long chemin (DAG) : DFS avec detection de cycles
    memo = {}; stack = set()
    def longest(a):
        if a in memo: return memo[a]
        if a in stack: raise ValueError("boucle")
        stack.add(a); i = ins[a]; n = a + i["size"]
        if i["cls"] == "bxcc":
            c2, b2, p2 = longest(n); cands = [(cost(i, True) + datacost(i), i["size"], [a]), (cost(i, False) + c2, i["size"] + b2, [a] + p2)]
            r = max(cands, key=lambda x: x[0] + W * ((x[1] + 3) // 4))
        elif i["cls"] == "bx" or (i["cls"] == "pop" and re.search(r"\bpc\b", i["ops"])): r = (cost(i, True) + datacost(i), i["size"], [a])
        else:
            outs = []
            if i["cls"] == "b": outs = [(i["tgt"], True)]
            elif i["cls"] == "bcc": outs = [(i["tgt"], True), (n, False)]
            else: outs = [(n, False)]
            best = None
            for t, tk in outs:
                if t not in ins: raise ValueError("branchement hors fonction")
                c, b, p = longest(t); cand = (cost(i, tk) + datacost(i) + c, i["size"] + b, [a] + p)
                if best is None or cand[0] + W * ((cand[1] + 3) // 4) > best[0] + W * ((best[1] + 3) // 4): best = cand
            r = best
        stack.discard(a); memo[a] = r; return r
    c, b, p = longest(order[0]); bound = c + W * ((b + 3) // 4)
    return dict(bound=bound, path_cost=path_cost, ins=ins, entry=order[0], longest_path=p)
