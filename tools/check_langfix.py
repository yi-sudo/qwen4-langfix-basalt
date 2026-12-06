# usage: python check_langfix.py test_langfix.out langfix.pt
# Compares test_langfix's corrected logits with the reference formula (the SGLang patch), element by element.
import numpy as np, torch, sys
d = torch.load(sys.argv[2] if len(sys.argv) > 2 else "langfix.pt", map_location="cpu")
raw = np.fromfile(sys.argv[1], dtype=np.float32)
T = int(raw[:1].view(np.int32)[0]); N = d["D"].shape[1]; V = d["A"].shape[0]
h = torch.from_numpy(raw[1:1 + T * N].reshape(T, N).copy())
got = torch.from_numpy(raw[1 + T * N:].reshape(T, V).copy())
z = h.double() @ d["D"].double().t() + d["b"].double()
p = torch.softmax(z, -1)
A = d["A"].double()
g = torch.ones(T, 1, dtype=torch.double)
ref = p @ A.t()
if "gate_t0" in d:   # v4 files: g * A.p + (1 - g) * agreed
    pm = p.max(-1, keepdim=True).values
    g = ((pm - d["gate_t0"]) / (d["gate_t1"] - d["gate_t0"])).clamp(0, 1)
    U, inv = torch.unique(A, dim=0, return_inverse=True)               # A depends only on the token's script class
    ok = (p >= pm.clamp(max=d.get("gate_rho", 0.1))).double().log()     # plausible languages 0, others -inf
    m = (U[None] + ok[:, None, :]).amax(-1)
    m = torch.where(U.amax(-1)[None] >= 0, m, torch.zeros_like(m))
    ref = g * ref + (1 - g) * m[:, inv]
ref = d["beta"] * ref
err = (got.double() - ref).abs()
print(f"T={T} max|err|={err.max().item():.3e} rel={err.max().item() / ref.abs().max().clamp_min(1e-30).item():.3e} "
      f"argmax lang per row={p.argmax(-1).tolist()}")
print("top probability per row:", [round(x, 3) for x in p.max(-1).values.tolist()])
print("gate per row:          ", [round(x, 3) for x in g.squeeze(1).tolist()])
