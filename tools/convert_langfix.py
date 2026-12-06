#!/usr/bin/env python3
"""langfix.pt (torch dict: D [K,N], b [K], A [V,K], beta, langs, optional gate_t0/gate_t1/gate_rho) -> langfix.bin for
Basalt (BASALT_LANGFIX).

Layout (little-endian):
  0  char[4]  magic "LFX1"
  4  u32      version: 1, or 2 when the file has the confidence gate (v4 and later)
  8  u32      n_lang  K
 12  u32      n_embd  N
 16  u32      n_vocab V
 20  f32      beta
 24  u32      names_bytes (K * 16)
 28  u32      reserved (0)
 -- version 2 only:
 32  f32      gate_t0
 36  f32      gate_t1      g = clamp((max p - t0) / (t1 - t0), 0, 1); t1 <= t0 turns the gate off
 40  f32      gate_rho     plausible languages: p_k >= min(rho, max p)
 44  u32      reserved (0)
     correction = beta * (g * A.p + (1 - g) * agreed), agreed[v] = max of A[v][k] over the plausible k (0 if no k has
     A[v][k] = 0); see langfix.hpp
 --
 ..  char[K][16]  language names, NUL padded
 ..  f32[K][N]    D
 ..  f32[K]       b
 ..  f32[V][K]    A (row v = the correction of token v per language)
A file without a gate is written as version 1, which builds from before the gate also read.
Usage: python convert_langfix.py langfix.pt langfix.bin
"""
import struct, sys
import numpy as np
import torch

src, dst = sys.argv[1], sys.argv[2]
d = torch.load(src, map_location="cpu")
D = d["D"].float().contiguous().numpy().astype("<f4")
b = d["b"].float().contiguous().numpy().astype("<f4")
A = d["A"].float().contiguous().numpy().astype("<f4")
beta = float(d["beta"])
langs = list(d["langs"])
K, N = D.shape
V = A.shape[0]
assert b.shape == (K,) and A.shape == (V, K) and len(langs) == K, "shape mismatch"
assert K <= 32, "Basalt's kernel takes at most 32 languages"
gate = (float(d["gate_t0"]), float(d["gate_t1"]), float(d.get("gate_rho", 0.1))) if "gate_t0" in d else None
names = b"".join(l.encode()[:15].ljust(16, b"\0") for l in langs)
with open(dst, "wb") as f:
    f.write(struct.pack("<4sIIIIfII", b"LFX1", 2 if gate else 1, K, N, V, beta, len(names), 0))
    if gate:
        f.write(struct.pack("<fffI", *gate, 0))
    f.write(names)
    f.write(D.tobytes()); f.write(b.tobytes()); f.write(A.tobytes())
print(f"wrote {dst}: version {2 if gate else 1} K={K} N={N} V={V} beta={beta} gate={gate} langs={langs}")
