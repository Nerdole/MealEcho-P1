import pickle, numpy as np, sys
P = pickle.load(open("/home/claude/nexus_robot/results_margin/cue_state_seed0.pkl", "rb"))["P"]
P = {k: np.array(v, dtype=np.float64) for k, v in P.items()}
names = ["Wz","Wr","Wn","Uz","Ur","Un","bz","br","bn","Wo","bo"]
def quant(w, bits):
    lv = 2 ** (bits - 1) - 1; s = np.abs(w).max() / lv; return np.round(w / s).astype(int), s
def emit(bits):
    out = ["float expf(float); float tanhf(float);", "#include <stdint.h>"]
    for n in names:
        q, s = quant(P[n].ravel(), bits)
        if bits == 8: out.append(f"static const int8_t {n}q[{len(q)}] = {{{','.join(map(str, q))}}}; static const float {n}s = {s:.9e}f;")
        else:
            pk = [((int(q[i]) & 15) | ((int(q[i + 1]) & 15) << 4)) if i + 1 < len(q) else (int(q[i]) & 15) for i in range(0, len(q), 2)]
            out.append(f"static const uint8_t {n}q[{len(pk)}] = {{{','.join(map(str, pk))}}}; static const float {n}s = {s:.9e}f;")
    if bits == 8: out.append("#define W(n,i) ((float)n##q[i]*n##s)")
    else: out.append("static inline int nib(const uint8_t*a,int i){int v=(a[i>>1]>>((i&1)*4))&15; return v>7?v-16:v;}\n#define W(n,i) ((float)nib(n##q,i)*n##s)")
    out.append("""static float h[16];
static float sg(float x){ return 1.0f/(1.0f+expf(-x)); }
uint8_t gru_step(const float x[10]){
  float z[16], r[16], n[16], hn[16];
  for(int j=0;j<16;j++){ float a=W(bz,j), b=W(br,j), c=W(bn,j), d=0;
    for(int i=0;i<10;i++){ a+=x[i]*W(Wz,i*16+j); b+=x[i]*W(Wr,i*16+j); c+=x[i]*W(Wn,i*16+j); }
    for(int i=0;i<16;i++){ a+=h[i]*W(Uz,i*16+j); b+=h[i]*W(Ur,i*16+j); d+=h[i]*W(Un,i*16+j); }
    z[j]=sg(a); r[j]=sg(b); n[j]=tanhf(c+r[j]*d); }
  for(int j=0;j<16;j++){ hn[j]=(1.0f-z[j])*n[j]+z[j]*h[j]; }
  for(int j=0;j<16;j++) h[j]=hn[j];
  float best=-1e30f; uint8_t arg=0;
  for(int k=0;k<4;k++){ float s=W(bo,k); for(int i=0;i<16;i++) s+=h[i]*W(Wo,i*4+k); if(s>best){best=s;arg=k;} }
  return arg; }""")
    return "\n".join(out)
for b in (8, 4): open(f"gru_q{b}.c", "w").write(emit(b))
# reference vectors: float64 numpy GRU with quantized weights, random obs sequences
rng = np.random.default_rng(0); sg_ = lambda a: 1 / (1 + np.exp(-a))
res = {}
for b in (8, 4):
    Q = {n: (quant(P[n].ravel(), b)[0] * quant(P[n].ravel(), b)[1]).reshape(P[n].shape) for n in names}
    seqs = []; h = np.zeros(16); X = []; C = []
    for s in range(300):
        h = np.zeros(16)
        for t in range(25):
            x = np.zeros(10); x[0:3] = rng.integers(0, 2, 3); x[3] = 0; x[4 + rng.integers(0, 3)] = 1; x[7 + rng.integers(0, 3)] = 1
            z = sg_(x @ Q["Wz"] + h @ Q["Uz"] + Q["bz"]); r = sg_(x @ Q["Wr"] + h @ Q["Ur"] + Q["br"]); n = np.tanh(x @ Q["Wn"] + r * (h @ Q["Un"]) + Q["bn"])
            h = (1 - z) * n + z * h; c = int(np.argmax(h @ Q["Wo"] + Q["bo"])); X.append(x); C.append((s, t, c))
    with open(f"vec_q{b}.h", "w") as f:
        f.write("static const float VX[][10]={" + ",".join("{" + ",".join(f"{v:.1f}" for v in x) + "}" for x in X) + "};\nstatic const int VC[][3]={" + ",".join("{%d,%d,%d}" % c for c in C) + "};\n#define NV %d\n" % len(C))
