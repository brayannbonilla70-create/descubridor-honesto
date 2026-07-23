/*
 * labs_motor.c — Motor LABS ultrarrápido en C
 *
 * Cambios v2:
 *   - Tenure mínimo N/4, máximo N/2 (antes era libre, muy permisivo)
 *   - Nuevo kick estilo 5: "guiado por C_k"
 *     Flipea los bits que más contribuyen a los 3 lags con mayor |C_k|²
 *     En vez de perturbar ciegamente, ataca la causa de la energía alta
 *
 * Compila con:
 *   gcc -O3 -march=native -ffast-math -shared -fPIC -o labs_motor.so labs_motor.c
 */

#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* ── Energía exacta ─────────────────────────────────────────────────────── */

long long labs_energia(const int *s, int N) {
    long long E = 0;
    for (int k = 1; k < N; k++) {
        int c = 0;
        for (int i = 0; i < N - k; i++)
            c += s[i] * s[i + k];
        E += (long long)c * c;
    }
    return E;
}

/* ── Inicializar vector C ───────────────────────────────────────────────── */

void labs_init_C(const int *s, int N, int *C) {
    for (int k = 1; k < N; k++) {
        int c = 0;
        for (int i = 0; i < N - k; i++)
            c += s[i] * s[i + k];
        C[k] = c;
    }
}

/* ── Delta de energía al flipear bit j ──────────────────────────────────── */

long long labs_delta_flip(const int *s, const int *C, int N, int j) {
    long long dE = 0;
    int sj = s[j];
    for (int k = 1; k < N; k++) {
        int old_c = C[k];
        int new_c = old_c;
        if (j + k < N)
            new_c -= 2 * sj * s[j + k];
        if (j >= k)
            new_c -= 2 * sj * s[j - k];
        dE += (long long)new_c * new_c - (long long)old_c * old_c;
    }
    return dE;
}

/* ── Aplicar flip del bit j y actualizar C ─────────────────────────────── */

void labs_aplicar(int *s, int *C, int N, int j) {
    int sj = s[j];
    for (int k = 1; k < N; k++) {
        if (j + k < N)
            C[k] -= 2 * sj * s[j + k];
        if (j >= k)
            C[k] -= 2 * sj * s[j - k];
    }
    s[j] = -sj;
}

/* ── RNG xorshift64 ─────────────────────────────────────────────────────── */

static uint64_t rng_state = 0;

void labs_rng_seed(uint64_t seed) {
    rng_state = seed ? seed : 1234567891011ULL;
}

static inline uint64_t rng_next(void) {
    rng_state ^= rng_state << 13;
    rng_state ^= rng_state >> 7;
    rng_state ^= rng_state << 17;
    return rng_state;
}

static inline int rng_range(int n) {
    return (int)(rng_next() % (uint64_t)n);
}

/* ── Kick guiado por C_k ────────────────────────────────────────────────── */
/*
 * Encuentra los 3 lags con mayor |C[k]|² y calcula qué bits los refuerzan.
 * Flipea los n_flips bits con mayor score acumulado.
 * Esto ataca directamente la causa estructural de la energía alta.
 */
static void kick_guiado_Ck(int *s, int *C, int N, int n_flips) {
    /* Top-3 lags por energía */
    int top_lags[3] = {1, 2, 3};
    long long top_vals[3] = {0, 0, 0};
    for (int k = 1; k < N; k++) {
        long long v = (long long)C[k] * C[k];
        if (v > top_vals[0]) {
            top_vals[2] = top_vals[1]; top_lags[2] = top_lags[1];
            top_vals[1] = top_vals[0]; top_lags[1] = top_lags[0];
            top_vals[0] = v;           top_lags[0] = k;
        } else if (v > top_vals[1]) {
            top_vals[2] = top_vals[1]; top_lags[2] = top_lags[1];
            top_vals[1] = v;           top_lags[1] = k;
        } else if (v > top_vals[2]) {
            top_vals[2] = v;           top_lags[2] = k;
        }
    }

    /* Score por bit: cuánto refuerza los lags malos */
    long long *score = (long long *)calloc(N, sizeof(long long));
    for (int t = 0; t < 3; t++) {
        int k  = top_lags[t];
        int ck = C[k];
        if (ck == 0) continue;
        for (int i = 0; i < N - k; i++) {
            if (s[i] * s[i+k] * ck > 0) {
                score[i]   += top_vals[t];
                score[i+k] += top_vals[t];
            }
        }
    }

    /* Elegir top n_flips bits sin repetir */
    char *usado = (char *)calloc(N, 1);
    for (int f = 0; f < n_flips; f++) {
        int best = -1;
        for (int i = 0; i < N; i++)
            if (!usado[i] && (best < 0 || score[i] > score[best]))
                best = i;
        if (best < 0) break;
        labs_aplicar(s, C, N, best);
        usado[best] = 1;
    }

    free(score);
    free(usado);
}

/* ── Loop tabú completo en C ────────────────────────────────────────────── */

long long labs_tabu_run(
    const int *s_in,
    int N,
    long long OPT,
    int max_iters,
    int tenure,
    int kick_umbral,
    int max_kicks,
    int *s_best
) {
    int *s      = (int *)malloc(N * sizeof(int));
    int *C      = (int *)malloc(N * sizeof(int));
    int *s_loc  = (int *)malloc(N * sizeof(int));
    int *tabu_h = (int *)malloc(N * sizeof(int));

    memcpy(s, s_in, N * sizeof(int));
    labs_init_C(s, N, C);
    long long E = labs_energia(s, N);

    long long bestE = E;
    memcpy(s_best, s, N * sizeof(int));
    memcpy(s_loc,  s, N * sizeof(int));

    for (int i = 0; i < N; i++) tabu_h[i] = -1;

    int sin  = 0;
    int kicks = 0;

    /* MEJORA: tenure mínimo N/4, máximo N/2 */
    int tenure_actual = (tenure > N/4) ? tenure : N/4;
    int tenure_max    = N / 2;
    if (tenure_max < tenure_actual * 2) tenure_max = tenure_actual * 2;

    /* 6 estilos de kick: 0-4 originales + 5=guiado_Ck */
    int kick_ciclo = 0;

    for (int it = 0; it < max_iters; it++) {

        int    best_j     = -1;
        long long best_dE = 0;
        int    fallback_j = 0;
        long long fallback_dE = 0;
        int first = 1;

        for (int j = 0; j < N; j++) {
            long long dE = labs_delta_flip(s, C, N, j);
            if (first || dE < fallback_dE) {
                fallback_dE = dE; fallback_j = j;
            }
            int permitido = (tabu_h[j] <= it) || (E + dE < bestE);
            if (permitido && (best_j < 0 || dE < best_dE)) {
                best_dE = dE; best_j = j;
            }
            first = 0;
        }

        int j        = (best_j >= 0) ? best_j    : fallback_j;
        long long dE = (best_j >= 0) ? best_dE   : fallback_dE;

        labs_aplicar(s, C, N, j);
        E += dE;
        tabu_h[j] = it + tenure_actual;

        if (E < bestE) {
            bestE = E;
            memcpy(s_best, s, N * sizeof(int));
            memcpy(s_loc,  s, N * sizeof(int));
            sin           = 0;
            kicks         = 0;
            tenure_actual = N / 4;   /* reset al mínimo tras mejora */
            if (bestE <= OPT) goto fin;
        } else {
            sin++;
            if (sin >= kick_umbral) {
                kicks++;
                if (kicks > max_kicks) goto fin;

                memcpy(s, s_loc, N * sizeof(int));
                int estilo = kick_ciclo % 6;
                kick_ciclo++;

                if (estilo == 0) {
                    int largo = N / 3 + rng_range(N / 6 + 1);
                    if (largo > N) largo = N;
                    int ini = rng_range(N - largo + 1);
                    for (int i = ini; i < ini + largo; i++) s[i] = -s[i];

                } else if (estilo == 1) {
                    int k = N * 3 / 8 + rng_range(N / 4 + 1);
                    if (k > N) k = N;
                    int *idx = (int *)malloc(N * sizeof(int));
                    for (int i = 0; i < N; i++) idx[i] = i;
                    for (int i = 0; i < k; i++) {
                        int r = i + rng_range(N - i);
                        int tmp = idx[i]; idx[i] = idx[r]; idx[r] = tmp;
                        s[idx[i]] = -s[idx[i]];
                    }
                    free(idx);

                } else if (estilo == 2) {
                    for (int b = 0; b < 2; b++) {
                        int largo = N / 6 + rng_range(N / 12 + 1);
                        if (largo < 1) largo = 1;
                        if (largo > N) largo = N;
                        int ini = rng_range(N - largo + 1);
                        for (int i = ini; i < ini + largo; i++) s[i] = -s[i];
                    }

                } else if (estilo == 3) {
                    int largo = N / 5 + rng_range(N / 10 + 1);
                    if (largo > N) largo = N;
                    int ini = rng_range(N - largo + 1);
                    for (int i = ini; i < ini + largo; i++) s[i] = -s[i];
                    int k = 2 + rng_range(N / 10 + 1);
                    for (int i = 0; i < k; i++) s[rng_range(N)] = -s[rng_range(N)];

                } else if (estilo == 4) {
                    int largo = N / 4 + rng_range(N / 4 + 1);
                    if (largo > N) largo = N;
                    int ini = rng_range(N - largo + 1);
                    int fin_seg = ini + largo - 1;
                    while (ini < fin_seg) {
                        int tmp = s[ini]; s[ini] = s[fin_seg]; s[fin_seg] = tmp;
                        ini++; fin_seg--;
                    }

                } else {
                    /* estilo 5: kick guiado por C_k */
                    labs_init_C(s, N, C);
                    int n_flips = N / 8 + rng_range(N / 8 + 1);
                    if (n_flips < 3) n_flips = 3;
                    kick_guiado_Ck(s, C, N, n_flips);
                }

                labs_init_C(s, N, C);
                E = labs_energia(s, N);
                for (int i = 0; i < N; i++) tabu_h[i] = -1;
                sin = 0;
                /* tenure sube progresivamente con cada kick */
                tenure_actual = N/4 + kicks * (N / 10);
                if (tenure_actual > tenure_max) tenure_actual = tenure_max;
            }
        }
    }

fin:
    free(s); free(C); free(s_loc); free(tabu_h);
    return bestE;
}
