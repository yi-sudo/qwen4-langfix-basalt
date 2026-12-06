#!/usr/bin/env python3
"""langfix.pt (torch dict: D [K,N], b [K], A [V,K], beta, langs) -> langfix.bin for Basalt (BASALT_LANGFIX).

Layout (little-endian):
  0  char[4]  magic "LFX1"
  4  u32      version (1)
  8  u32      n_lang  K
 12  u32      n_embd  N
 16  u32      n_vocab V
 20  f32      beta
 24  u32      names_bytes (K * 16)
 28  u32      reserved (0)
 32  char[K][16]  language names, NUL padded
 ..  f32[K][N]    D
 ..  f32[K]       b
 ..  f32[V][K]    A (row v = the correction of token v per language)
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
names = b"".join(l.encode()[:15].ljust(16, b"\0") for l in langs)
with open(dst, "wb") as f:
    f.write(struct.pack("<4sIIIIfII", b"LFX1", 1, K, N, V, beta, len(names), 0))
    f.write(names)
    f.write(D.tobytes()); f.write(b.tobytes()); f.write(A.tobytes())
print(f"wrote {dst}: K={K} N={N} V={V} beta={beta} langs={langs}")
