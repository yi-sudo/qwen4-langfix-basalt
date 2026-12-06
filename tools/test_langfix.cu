// Unit check of langfix_apply against a host reference: random h rows, zero logits; writes h and the corrected
// logits for check_langfix.py. build: nvcc -std=c++20 -I include test_langfix.cu src/models/qwen4exp/kernels/langfix.cu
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
    for (auto& x : h) x = nd(rng);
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
