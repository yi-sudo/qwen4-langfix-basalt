// Unit check of langfix_apply against a host reference: random h rows, zero logits; writes h and the corrected
// logits for check_langfix.py. build: nvcc -std=c++20 -I include test_langfix.cu src/models/qwen4exp/kernels/langfix.cu
// run:   BASALT_LANGFIX=langfix.bin ./test_langfix [T] [S]
#include "basalt/models/qwen4exp/kernels/langfix.hpp"
#include <cuda_runtime.h>
#include <cstdio>
#include <random>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    const int T = argc > 1 ? std::atoi(argv[1]) : 13;
    const int N = 2048, V = 248320;
    std::string err;
    if (!basalt::kernels::langfix_prepare(N, V, err)) { std::fprintf(stderr, "%s\n", err.c_str()); return 1; }
    std::mt19937 rng(7);
    std::normal_distribution<float> nd(0.0f, 1.0f);
    std::vector<float> h((size_t) T * N), lg((size_t) T * V, 0.0f);
    // row t is scaled by (t + 1) / T * S (argv[2], default 1): from a flat to a peaked probe, so a file with a
    // confidence gate is checked on rows below, inside and above its ramp
    const float S = argc > 2 ? std::atof(argv[2]) : 1.0f;
    for (size_t i = 0; i < h.size(); ++i) h[i] = nd(rng) * (float) ((i / N) + 1) / (float) T * S;
    float *dh, *dl, *ds;
    cudaMalloc(&dh, h.size() * 4); cudaMalloc(&dl, lg.size() * 4);
    cudaMalloc(&ds, basalt::kernels::langfix_scratch_floats(T) * 4);
    cudaMemcpy(dh, h.data(), h.size() * 4, cudaMemcpyHostToDevice);
    cudaMemcpy(dl, lg.data(), lg.size() * 4, cudaMemcpyHostToDevice);
    basalt::kernels::langfix_apply(dh, dl, T, N, V, ds, nullptr);
    cudaMemcpy(lg.data(), dl, lg.size() * 4, cudaMemcpyDeviceToHost);
    std::printf("cuda: %s\n", cudaGetErrorString(cudaGetLastError()));
    std::FILE* f = std::fopen("test_langfix.out", "wb");
    std::fwrite(&T, 4, 1, f);
    std::fwrite(h.data(), 4, h.size(), f);
    std::fwrite(lg.data(), 4, lg.size(), f);
    std::fclose(f);
    return 0;
}
