#include <cmath>
#include <algorithm>
using namespace std;

struct V {
  float x, y, z;
};

extern "C" void draw(unsigned char* src, unsigned char* dst, V* v,
                     int w, int h, int W, int H, int nx, int ny) {
  auto tri = [&](int i, int j, int k) {
    V a = v[i], b = v[j], c = v[k];
    float bx = b.x - a.x, by = b.y - a.y;
    float cx = c.x - a.x, cy = c.y - a.y;
    float D = bx * cy - by * cx;
    if (D <= 0) return;
    int l = max(0, (int)ceil(min({a.x, b.x, c.x})));
    int r = min(W - 1, (int)max({a.x, b.x, c.x}));
    int t = max(0, (int)ceil(min({a.y, b.y, c.y})));
    int d = min(H - 1, (int)max({a.y, b.y, c.y}));
    for (int y = t; y <= d; y++) {
      for (int x = l; x <= r; x++) {
        float u = ((x - a.x) * cy - (y - a.y) * cx) / D;
        float q = ((y - a.y) * bx - (x - a.x) * by) / D;
        float p = 1 - u - q;
        if (min({u, p, q}) < -0.0001f) continue;
        p /= a.z;
        u /= b.z;
        q /= c.z;
        float s = 1 / (p + u + q);
        float X = (p * (i % nx) + u * (j % nx) + q * (k % nx)) * s * (w - 1) / (nx - 1);
        float Y = (p * (i / nx) + u * (j / nx) + q * (k / nx)) * s * (h - 1) / (ny - 1);
        int m = clamp((int)X, 0, w - 2);
        int n = clamp((int)Y, 0, h - 2);
        X -= m;
        Y -= n;
        auto f = src + 3 * (n * w + m);
        for (int ch = 0; ch < 3; ch++, f++) {
          dst[(y * W + x) * 3 + ch] =
              (1 - Y) * ((1 - X) * f[0] + X * f[3]) +
              Y * ((1 - X) * f[3 * w] + X * f[3 * w + 3]);
        }
      }
    }
  };
  for (int y = 0; y < ny - 1; y++) {
    for (int x = 0; x < nx - 1; x++) {
      int a = y * nx + x;
      tri(a, a + 1, a + nx);
      tri(a + 1, a + nx + 1, a + nx);
    }
  }
}
