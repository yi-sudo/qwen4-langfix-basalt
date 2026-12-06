import numpy as np, torch, sys
# usage: python check_langfix.py test_langfix.out langfix.pt
d = torch.load(sys.argv[2] if len(sys.argv) > 2 else "langfix.pt", map_location="cpu")
raw = np.fromfile(sys.argv[1], dtype=np.float32)
T = int(raw[:1].view(np.int32)[0]); N = 2048; V = 248320
h = torch.from_numpy(raw[1:1 + T * N].reshape(T, N).copy())
got = torch.from_numpy(raw[1 + T * N:].reshape(T, V).copy())
# the SGLang formula, scaled h like a real activation range would not matter: same math
z = h.double() @ d["D"].double().t() + d["b"].double()
p = torch.softmax(z, -1)
ref = d["beta"] * (p @ d["A"].double().t())
err = (got.double() - ref).abs()
print(f"T={T} max|err|={err.max().item():.3e} rel={err.max().item() / ref.abs().max().item():.3e} "
      f"argmax lang per row={p.argmax(-1).tolist()}")
