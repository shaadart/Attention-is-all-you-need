// Source-filter voice: glottal flow derivative + aspiration through a five-formant cascade,
// with a parallel frication branch. Frame params interpolate linearly.
#include <math.h>
#include <stdint.h>
#define NP 19
typedef struct { double a, b, c, y1, y2; } Res;
static uint64_t s0, s1;
static inline double uni(void) {
    uint64_t a = s0, b = s1; s0 = b; a ^= a << 23; s1 = a ^ b ^ (a >> 17) ^ (b >> 26);
    return ((s1 + b) >> 11) * (2.0 / 9007199254740992.0) - 1.0;
}
static inline double gau(void) { return (uni() + uni() + uni() + uni()) * 0.866; }
static void set(Res *r, double F, double B, double T) {
    double e = exp(-M_PI * B * T);
    r->c = -e * e; r->b = 2 * e * cos(2 * M_PI * F * T); r->a = 1 - r->b - r->c;
}
static inline double run(Res *r, double x) {
    double y = r->a * x + r->b * r->y1 + r->c * r->y2; r->y2 = r->y1; r->y1 = y; return y;
}
void synth(int frames, int hop, int sr, const float *P, float *out, uint64_t seed, double jit, double shim) {
    Res f[5] = {{0}}; Res nz = {0}; double T = 1.0 / sr, ph = 0, tilt = 0, jf = 1, sf = 1, odd = 0;
    s0 = seed * 2654435761u + 88172645463325252ull; s1 = seed ^ 0x9E3779B97F4A7C15ull;
    for (int i = 0; i < 40; i++) uni();
    double slowj = 0;
    for (int fr = 0; fr + 1 < frames; fr++) {
        const float *a = P + fr * NP, *b = a + NP;
        for (int n = 0; n < hop; n++) {
            double w = (double)n / hop;
#define L(k) (a[k] + (b[k] - a[k]) * w)
            if ((n & 7) == 0) {
                for (int k = 0; k < 5; k++) set(&f[k], L(9 + k), L(14 + k), T);
                double nb = L(8) < 100 ? 100 : L(8), nc = L(7) < 100 ? 100 : L(7);
                set(&nz, nc, nb, T); nz.a = (1 - exp(-2 * M_PI * nb * T));
            }
            double f0 = L(0) * jf * (1 + slowj); double av = L(1), ah = L(2), af = L(3), oq = L(4), tl = L(5), fry = L(6);
            ph += f0 * T;
            if (ph >= 1) {
                ph -= 1; odd = !odd;
                jf = 1 + jit * (1 + 3 * fry) * gau(); sf = 1 + shim * (1 + 2 * fry) * gau();
                slowj = slowj * .995 + .0009 * gau();
            }
            double te = oq, tp = .62 * te, g = 0, open = ph < te;
            if (ph < tp) g = (M_PI / (2 * tp)) * sin(M_PI * ph / tp);
            else if (ph < te) g = -(M_PI / (2 * (te - tp))) * sin(M_PI * (ph - tp) / (2 * (te - tp)));
            double amp = av * sf * (odd ? 1 - fry : 1);
            double src = g * amp * .22;
            tilt = (1 - tl) * src + tl * tilt;
            double asp = ah * uni() * (.35 + .65 * open);
            double y = tilt + asp;
            for (int k = 0; k < 5; k++) y = run(&f[k], y);
            double nx = run(&nz, uni()) * af;
            out[fr * hop + n] = (float)(y + nx);
        }
    }
}
