"""CompiledController -> C. Aucune logique scientifique : serialisation des tables."""
import hashlib, re
def generate_c(ctrl, name="orphan_ctrl"):
    N = ctrl.n_states; O = len(ctrl.obs_ids); ty = "uint8_t" if max(N, O, 5) < 256 else "uint16_t"
    rows = lambda tab: ",\n".join("    {" + ", ".join(str(tab[(k, o)]) for o in range(O)) + "}" for k in range(N))
    return f"""/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : {N} etats x {O} observations. */
#include <stdint.h>
#define {name.upper()}_N_STATES {N}
#define {name.upper()}_N_OBS {O}
#define {name.upper()}_INITIAL {ctrl.initial_state}
static const {ty} {name}_CMD[{N}][{O}] = {{
{rows(ctrl.cmd)}
}};
static const {ty} {name}_NEXT[{N}][{O}] = {{
{rows(ctrl.nxt)}
}};
/* obs hors table : commande 0, etat inchange. */
unsigned {name}_initial(void) {{ return {ctrl.initial_state}u; }}
unsigned {name}_step(unsigned *state, unsigned obs) {{
    unsigned c;
    if (obs >= {O}u) return 0u;
    c = {name}_CMD[*state][obs];
    *state = {name}_NEXT[*state][obs];
    return c;
}}
"""
def sha(src): return hashlib.sha256(src.encode()).hexdigest()
FORBIDDEN = re.compile(r"\b(float|double|tanh|exp|malloc|math\.h)\b")
def has_forbidden(src): return bool(FORBIDDEN.search(src))
