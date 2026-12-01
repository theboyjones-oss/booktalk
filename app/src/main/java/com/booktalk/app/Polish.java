package com.booktalk.app;

/**
 * Tidies every rendered clip (AI, accent and effected phone voices) so sentences join smoothly:
 *  - trims the dead air the engines leave at the start (Supertonic ≈0.45 s) and end, keeping a little for soft sounds
 *  - shortens over-long silences inside a sentence (> 0.35 s → 0.28 s)
 *  - evens out loudness between clips (to about −20 dBFS) with a soft limiter, so nothing jumps or distorts
 *  - tiny fades so clips never click
 * The app's own sentence / paragraph pauses are added afterwards, so they're now the only gaps you hear.
 */
final class Polish {
    private Polish() { }

    static short[] apply(short[] a, int sr) {
        if (a == null || a.length < sr / 20) return a;
        int n = a.length, win = Math.max(1, sr / 100);            // 10 ms windows
        int nw = n / win;
        if (nw < 3) return a;
        float[] e = new float[nw]; float peakE = 0;
        for (int w = 0; w < nw; w++) {
            double s = 0; int o = w * win;
            for (int i = 0; i < win; i++) { float x = a[o + i] / 32768f; s += x * x; }
            e[w] = (float) Math.sqrt(s / win); peakE = Math.max(peakE, e[w]);
        }
        if (peakE < 0.003f) return a;                              // silence or near-silence: leave alone
        float thr = Math.max(0.003f, peakE * 0.025f);           // ≈ −32 dB below the loudest part: catches soft h / f / s
        int first = -1, last = -1;
        for (int w = 0; w < nw; w++) if (e[w] > thr) { if (first < 0) first = w; last = w; }
        if (first < 0) return a;

        int start = Math.max(0, (first - 6) * win);                // keep 60 ms before the first sound
        int end = Math.min(n, (last + 1) * win + sr * 7 / 100);    // and 70 ms after the last

        // copy, shortening long silences inside the clip
        short[] out = new short[end - start]; int m = 0;
        int maxGapW = 35, keepGapW = 28, xf = Math.max(1, sr / 200); // > 350 ms → 280 ms, 5 ms crossfade
        int i = start;
        while (i < end) {
            int wi = i / win;
            if (wi < nw && wi > first && wi < last && e[wi] <= thr) {
                int r = wi; while (r < nw && r < last && e[r] <= thr) r++;
                int gapW = r - wi;
                if (gapW > maxGapW) {
                    int keepHalf = keepGapW / 2 * win, gapStart = wi * win, gapEnd = r * win;
                    int copyTo = Math.min(end, gapStart + keepHalf);
                    for (; i < copyTo; i++) out[m++] = a[i];
                    int resume = gapEnd - keepHalf;
                    // crossfade the join (all quiet anyway, but keeps it seamless)
                    for (int k = 0; k < xf && m - xf + k >= 0 && resume + k < end; k++) {
                        float t = k / (float) xf;
                        out[m - xf + k] = (short) (out[m - xf + k] * (1 - t) + a[resume + k] * t);
                    }
                    i = resume + xf; if (i >= end) break;
                    continue;
                }
                int copyTo = Math.min(end, r * win);
                for (; i < copyTo; i++) out[m++] = a[i];
                continue;
            }
            out[m++] = a[i++];
        }

        // loudness: RMS of the sounding parts → about −20 dBFS, gain kept between 0.5× and 3×
        double s = 0; long cnt = 0;
        for (int k = 0; k + win <= m; k += win) {
            double ws = 0; for (int j = 0; j < win; j++) { float x = out[k + j] / 32768f; ws += x * x; }
            if (Math.sqrt(ws / win) > thr) { s += ws; cnt += win; }
        }
        float gain = 1f;
        if (cnt > 0) {
            float rms = (float) Math.sqrt(s / cnt);
            gain = Math.max(0.5f, Math.min(3f, 0.1f / Math.max(1e-4f, rms)));
        }
        int fin = Math.max(1, sr * 6 / 1000), fout = Math.max(1, sr / 100);
        short[] r = new short[m];
        for (int k = 0; k < m; k++) {
            float x = out[k] / 32768f * gain;
            // soft limiter above 0.8
            float ax = Math.abs(x);
            if (ax > 0.8f) x = Math.signum(x) * (0.8f + 0.2f * (float) Math.tanh((ax - 0.8f) / 0.2f));
            if (k < fin) x *= k / (float) fin;
            if (k > m - fout) x *= (m - k) / (float) fout;
            r[k] = (short) Math.max(-32767, Math.min(32767, Math.round(x * 32767f)));
        }
        return r;
    }
}
