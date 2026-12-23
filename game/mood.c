/* mooD: a one-room shooter for a small RISC-V processor (RV32IM, 512 KB, no operating system).
   Dust has got into the clean room. Blow it away before it ruins the yield.
   Everything on screen is computed here: walls, light, creatures, letters. No image files. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef long long s64;
#define KEYS (*(volatile u32 *)0x10000000)
#define TIME (*(volatile u32 *)0x10000004)
#define SHOW (*(volatile u32 *)0x10000008)
enum { UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, FIRE = 16, START = 32, SLEFT = 64, SRIGHT = 128 };
#define W 320
#define H 200
#define VH 168                      /* height of the 3D view, the rest is the status bar */
#define MW 16
#define MH 13
#define F1 65536
#define N 64                        /* texture size */
#define FOES 8
#define SHOTS 8

u8 screen[W * H]; u32 palette[256];
enum { TITLE, PLAY, WIN, LOSE };
enum { SLEEP, CHASE, SPIT, HURT, DYING, GONE };
struct foe { int x, y, hp, seen, mode, t, wait, wob; };
struct { int phase, x, y, angle, hp, nfoes; struct foe foe[FOES]; } state;
static struct { int x, y, dx, dy, on; } shot[SHOTS];

static const char map[MH][MW + 1] = {
  "PPPP####YYYY####",
  "#..............#",
  "#..............C",
  "#..CC......##..C",
  "#..CC......##..#",
  "#..............#",
  "D......XX......#",
  "D......XX......P",
  "#..............P",
  "#..C........C..#",
  "#..C........C..#",
  "#..............#",
  "####CCCC##PP####" };
static const int home[FOES][2] = { {27, 4}, {27, 13}, {27, 22}, {19, 3}, {3, 22}, {4, 4}, {5, 14}, {29, 9} };  /* half tiles */
static const int lamp[6][3] = { {4 * 8, 2 * 8, 170}, {13 * 8, 6 * 8, 190}, {8 * 8, 10 * 8, 190}, {2 * 8, 8 * 8, 170}, {14 * 8, 10 * 8, 150}, {10 * 8, 9, 230} };

static u8 tex[6][N * N], art[8][N * N], light[MH * 8][MW * 8], shade[34][256], flow[MH][MW], gun[72 * 112];
static int sine[1024 + 256], depth[W], tick, cool, flash, hurt, bob, phase_t, walk; static u32 seed = 7;
#define cosine (sine + 256)

static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static inline int mul(int a, int b) { return (int)(((s64)a * b) >> 16); }
static inline int iabs(int a) { return a < 0 ? -a : a; }
static inline int lim(int a, int lo, int hi) { return a < lo ? lo : a > hi ? hi : a; }
static inline int solid(int x, int y) { return map[y][x] != '.'; }
static int root(u32 v) { u32 r = 0, b = 1u << 30; while (b > v) b >>= 2; while (b) { if (v >= r + b) { v -= r + b; r = (r >> 1) + b; } else r >>= 1; b >>= 2; } return (int)r; }
s64 __divdi3(s64 a, s64 b) {            /* the processor divides 32-bit numbers only; longer ones bit by bit */
  if (a == (int)a && b == (int)b && b != -1) return (int)a / (int)b;
  int neg = (a < 0) != (b < 0); unsigned long long n = a < 0 ? -a : a, d = b < 0 ? -b : b, q = 0, r = 0;
  for (int i = 63; i >= 0; i--) { r = r << 1 | (n >> i & 1); q <<= 1; if (r >= d) { r -= d; q |= 1; } }
  return neg ? -(s64)q : (s64)q;
}
void *memset(void *d, int c, u32 n) { u8 *p = d; while (n--) *p++ = (u8)c; return d; }
void *memcpy(void *d, const void *s, u32 n) { u8 *p = d; const u8 *q = s; while (n--) *p++ = *q++; return d; }

/* ---------- colours: 16 ramps of 16 shades */
enum { STEEL, BLUE, ORANGE, RED, YELLOW, GREEN, TEAL, DUST, VIOLET, WARM, DARK };
#define C(ramp, s) ((ramp) * 16 + (s))
static const u8 top[11][3] = { {214, 222, 228}, {96, 150, 230}, {255, 132, 40}, {250, 54, 34}, {255, 214, 84}, {92, 230, 110}, {80, 226, 226}, {196, 172, 140}, {188, 120, 255}, {255, 240, 214}, {92, 104, 120} };
static void colours(int red) {
  static int now = -1; if (red == now) return; now = red;
  for (int r = 0; r < 11; r++) for (int s = 0; s < 16; s++) {
    int c[3];
    for (int k = 0; k < 3; k++) {
      int v = top[r][k] * (s * s + 9 * s) / 360;
      if (s > 12) v += (255 - v) * (s - 12) / 9;
      v = k == 0 ? v + (255 - v) * red / 64 : v - v * red / 90;
      c[k] = v;
    }
    palette[r * 16 + s] = 0xff000000u | (u32)c[2] << 16 | (u32)c[1] << 8 | (u32)c[0];
  }
}

/* ---------- pictures, painted once at the start */
static int hash(int x, int y) { u32 h = (u32)(x * 374761393 + y * 668265263); h = (h ^ (h >> 13)) * 1274126177u; return (int)((h ^ (h >> 16)) & 255); }
static int cloud(int x, int y, int s) {            /* smooth noise 0..255, repeats after N */
  int m = N / s, xi = x / s, yi = y / s, fx = x % s, fy = y % s;
  int a = hash(xi % m, yi % m), b = hash((xi + 1) % m, yi % m), c = hash(xi % m, (yi + 1) % m), d = hash((xi + 1) % m, (yi + 1) % m);
  return ((a * (s - fx) + b * fx) * (s - fy) + (c * (s - fx) + d * fx) * fy) / (s * s);
}
static int bevel(int x, int y, int x0, int y0, int x1, int y1) { return (x == x0 || y == y0) ? 2 : (x == x1 || y == y1) ? -3 : 0; }
static void textures(void) {
  for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
    int i = y * N + x, g = cloud(x, y, 16) / 64 + (hash(x, y) & 1), brush = hash(7, y) / 86, v;
    /* 0 wall panel: two plates, a seam, screws, a kick strip */
    v = 8 + brush + g / 2 + (y < 40 ? bevel(x, y, 0, 0, 63, 39) : bevel(x, y, 0, 40, 63, 56));
    if (y >= 57) v = 2 + (y == 57) * 3;
    if ((x == 5 || x == 58) && (y == 5 || y == 34)) v = 3;
    if ((x == 6 || x == 59) && (y == 5 || y == 34)) v = 13;
    tex[0][i] = (u8)C(y >= 57 ? DARK : STEEL, lim(v, 0, 15));
    if (y >= 44 && y <= 47) tex[0][i] = (u8)C(ORANGE, 8 + g / 2 - (y == 47) * 4);
    /* 1 electronics cabinet */
    v = 5 + g / 2 + bevel(x % 32, y, 0, 0, 31, 63); tex[1][i] = (u8)C(DARK, lim(v + 1, 0, 15));
    { int cx = x % 32, cy = y % 16;
      if (cx > 3 && cx < 28 && cy > 2 && cy < 13) tex[1][i] = (u8)C(DARK, 1 + (cy == 12) * 6);
      if (cx > 5 && cx < 26 && (cy == 5 || cy == 8 || cy == 10) && cx % 4 < 2) { int h = hash(x / 4, y); tex[1][i] = (u8)(h > 150 ? C(GREEN, 13) : h > 96 ? C(ORANGE, 14) : h > 60 ? C(TEAL, 11) : C(DARK, 4)); } }
    /* 2 pipes */
    { int p = x % 16, r = iabs(p - 7); static const u8 ramp[4] = { STEEL, BLUE, YELLOW, STEEL };
      v = r > 6 ? 1 : 13 - (p - 4) * (p - 4) / 7; if (r <= 6 && (y % 32 < 5)) v += (y % 32 == 0) ? 2 : (y % 32 == 4) ? -4 : 1;
      tex[2][i] = (u8)C(ramp[x / 16], lim(v, 0, 15)); }
    /* 3 yellow window to the exposure room */
    { int fr = x < 4 || x > 59 || y < 8 || y > 46 || x == 31 || x == 32;
      if (fr) tex[3][i] = (u8)C(y > 56 ? DARK : STEEL, lim((y > 56 ? 2 : 8) + g / 2 + bevel(x, y, 0, 0, 63, 56), 0, 15));
      else { v = 10 + (46 - y) / 12 + cloud(x, y, 16) / 128; if ((x + y) % 40 < 4) v += 2; if (y > 30 && ((x > 9 && x < 24) || (x > 40 && x < 52 && y > 36))) v = 4; tex[3][i] = (u8)C(YELLOW, lim(v, 0, 15)); } }
    /* 4 air lock with warning stripes */
    { v = 7 + brush + g / 2 + bevel(x % 32, y, 0, 0, 31, 63);
      tex[4][i] = (u8)C(STEEL, lim(v, 0, 15));
      if (y > 26 && y < 36) tex[4][i] = (u8)(((x + y) & 15) < 8 ? C(ORANGE, 12) : C(DARK, 2));
      if (y > 8 && y < 20 && x % 32 > 8 && x % 32 < 23) tex[4][i] = (u8)C(TEAL, 5 + (y < 12) * 4); }
    /* 5 floor and ceiling: tile with holes */
    { int e = x % 32, f = y % 32, hx = e % 8 - 4, hy = f % 8 - 4;
      v = 8 + g / 2; if (e == 0 || f == 0) v = 4; else if (hx * hx + hy * hy < 4) v = 5; tex[5][i] = (u8)C(STEEL, v); }
  }
}
/* the creature: a ball of lint with one eye. 0,1 float, 2 spit, 3 hurt, 4..7 fall apart */
static void creature(void) {
  for (int f = 0; f < 8; f++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
    int sq = f == 1 ? 2 : 0, dx = (x - 32) * 16, dy = (y - 33 - sq) * (f == 1 ? 18 : 16), r = root((u32)(dx * dx + dy * dy)), c = 0;
    int tuft = cloud((x * 2 + 9 * f) & 63, (y * 2 + 5 * f) & 63, 8), edge = 330 + tuft / 2 - 40 + (hash(x / 2, y / 2 + f) & 31), hole = f > 3 ? (f - 3) * 58 : 0;
    if (r < edge + (f > 3 ? (f - 3) * 34 : 0)) {
      int lit = 9 - (dy + 60) / 70 - dx / 110 + (tuft - 128) / 42 + (hash(x, y + f) & 1);
      if (r > edge - 40) lit -= 2;
      c = C(DUST, lim(lit, 1, 13));
      if (f == 3) c = C(WARM, lim(lit + 3, 4, 15));
      if (hash(x + 3, y / 3 + 11) > 247) c = C(ORANGE, 11);
      if (f < 4) {
        int ex = (x - 32) * 16, ey = (y - 27 - sq) * 16, e = root((u32)(ex * ex + ey * ey)), lid = f == 3 ? 44 : f == 2 ? 180 : 110;
        if (e < 164 && iabs(ey) < lid) { c = e > 140 ? C(DARK, 1) : C(WARM, 14 - e / 40); if (e < 78) c = C(f == 2 ? RED : ORANGE, 14 - e / 14); if (e < 32) c = C(DARK, 0) + 1; if (iabs(ex + 32) < 14 && iabs(ey + 36) < 14) c = C(WARM, 15); }
        else if (e < 190 && iabs(ey) < lid + 30) c = C(DUST, 2);
        int mx = x - 32, my = y - 44 - sq, open = f == 2 ? 6 : 2;
        if (iabs(mx) < 12 && iabs(my) <= open - iabs(mx) / 5 + 1) { c = C(RED, 2); if (((mx + 40) & 3) < 2 && (my <= -open + 1 + (f == 2) || my >= open - 1 - iabs(mx) / 4)) c = C(WARM, 13); }
      }
      if (f > 3 && cloud(x, y, 8) * 2 / 3 + hash(x, y) / 3 < hole) c = 0;
    }
    art[f][y * N + x] = (u8)c;
  }
}
/* the ion blower in your hands, seen from behind */
static void blower(void) {
  for (int y = 0; y < 72; y++) for (int x = 0; x < 112; x++) {
    int c = 0, dx = x - 56, ad = iabs(dx);
    { int w = 11 + y / 6, s = 11 - (dx + 4) * (dx + 4) * 9 / (w * w); if (y > 6 && y < 46 && ad < w) { int q = y % 9; c = C(DARK, lim(s + 1, 1, 13)); if (q < 2) c = C(DARK, 1); if (y == 16 || y == 17 || y == 34 || y == 35) c = C(ORANGE, lim(s + 2, 4, 15)); } }
    if (y > 20 && y < 50 && ad > 19 && ad < 25) c = C(STEEL, 12 - iabs(ad - 21) * 3 - (y == 21) * -2);                    /* gas tubes beside the barrel */
    if (y > 40) { int w = 27 + (y - 41) / 2; if (ad < w) { int s = 10 - (y - 41) / 6 - (dx > 0) - (ad > w - 3) * 3; if (y < 43) s = 14; c = C(STEEL, lim(s, 2, 15)); if (y > 45 && y < 59 && ad < 17) { c = C(DARK, 1); if (y > 47 && y < 57 && ad < 15 && (x & 3)) c = C(TEAL, dx + 15 > (y - 47) * 3 ? 12 : 6); } if (y > 47 && y < 52 && ad > 20 && ad < 24) c = C(dx < 0 ? RED : GREEN, 13); } }
    if (y <= 12) { int ey = (y - 6) * 2, d = dx * dx + ey * ey; if (d < 14 * 14) c = C(STEEL, 14 - y / 2); if (d < 10 * 10) c = C(DARK, 1); if (d < 40) c = C(TEAL, 11); }
    { int hx = ad - 43, top = 50 + hx * hx / 26, in = hx > -13 && hx < 13;                       /* white gloves: four fingers over the grip */
      if (in && y > top) { int f = (y - top) % 7; c = C(WARM, lim(13 - (dx > 0) * 2 - iabs(f - 3) - (hx > 6 ? hx - 6 : 0) / 2, 3, 14)); if (f == 0) c = C(WARM, 4); if (hx > 8 || y > top + 28) c = C(WARM, lim(11 - (hx - 8), 3, 11)); } }
    gun[y * 112 + x] = (u8)c;
  }
}
/* light on the floor, with shadows behind every pillar; computed once like the hall above */
static void bake(void) {
  for (int y = 0; y < MH * 8; y++) for (int x = 0; x < MW * 8; x++) {
    int sum = 5, amber = 0;
    if (!solid(x >> 3, y >> 3)) for (int l = 0; l < 6; l++) {
      int dx = lamp[l][0] - x, dy = lamp[l][1] - y, d2 = dx * dx + dy * dy, n = root((u32)d2) + 1, hit = 0;
      if (d2 > 60 * 60) continue;
      for (int i = 1; i < n && !hit; i++) hit = solid((x * n + dx * i) / n >> 3, (y * n + dy * i) / n >> 3);
      if (!hit) { int v = lamp[l][2] * 24 / (d2 * 4 / 3 + 300); if (l == 5) amber = v; else sum += v; }
    }
    light[y][x] = (u8)(lim(sum + amber, 0, 16) | (amber * 2 > sum - 2 ? 64 : 0));   /* 64: lit by the yellow window */
  }
  for (int l = 0; l < 17; l++) for (int c = 0; c < 256; c++) { int s = (c & 15) * l * 5 / 64; if (l && (c & 15) && !s) s = 1; s = lim(s, 0, 15); shade[l][c] = (u8)((c & 240) | s); shade[l + 17][c] = (u8)(((c >> 4) == STEEL || (c >> 4) == DARK || (c >> 4) == DUST ? YELLOW * 16 : c & 240) | s); }
}

/* ---------- letters: 5 x 7 dots, drawn for this game */
static const char glyphs[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789%:.-mo";
static const u8 font[][7] = {
  {14,17,17,31,17,17,17},{30,17,17,30,17,17,30},{15,16,16,16,16,16,15},{30,17,17,17,17,17,30},{31,16,16,30,16,16,31},{31,16,16,30,16,16,16},{15,16,16,19,17,17,15},{17,17,17,31,17,17,17},{14,4,4,4,4,4,14},{1,1,1,1,1,17,14},{17,18,20,24,20,18,17},{16,16,16,16,16,16,31},{17,27,21,21,17,17,17},
  {17,25,21,19,17,17,17},{14,17,17,17,17,17,14},{30,17,17,30,16,16,16},{14,17,17,17,21,18,13},{30,17,17,30,20,18,17},{15,16,16,14,1,1,30},{31,4,4,4,4,4,4},{17,17,17,17,17,17,14},{17,17,17,17,17,10,4},{17,17,17,21,21,27,17},{17,10,4,4,4,10,17},{17,10,4,4,4,4,4},{31,1,2,4,8,16,31},
  {14,17,19,21,25,17,14},{4,12,4,4,4,4,14},{14,17,1,6,8,16,31},{30,1,1,14,1,1,30},{2,6,10,18,31,2,2},{31,16,30,1,1,17,14},{14,16,30,17,17,17,14},{31,1,2,4,4,8,8},{14,17,17,14,17,17,14},{14,17,17,15,1,1,14},
  {25,26,2,4,8,11,19},{0,4,0,0,0,4,0},{0,0,0,0,0,0,4},{0,0,0,14,0,0,0},
  {0,0,26,21,21,21,21},{0,0,14,17,17,17,14} };
static void dot(int x, int y, int k, int c) { for (int j = 0; j < k; j++) for (int i = 0; i < k; i++) { int a = x + i, b = y + j; if (a >= 0 && a < W && b >= 0 && b < H) screen[b * W + a] = (u8)c; } }
static void text(const char *s, int x, int y, int k, int ramp, int s0, int s1) {
  for (; *s; s++, x += 6 * k) for (int g = 0; glyphs[g]; g++) if (glyphs[g] == *s)
    for (int pass = 0; pass < 2; pass++) for (int j = 0; j < 7; j++) for (int i = 0; i < 5; i++) if (font[g][j] >> (4 - i) & 1) dot(x + i * k + (pass ? 0 : (k + 1) / 2), y + j * k + (pass ? 0 : (k + 1) / 2), k, pass ? C(ramp, s0 + (s1 - s0) * j / 6) : C(DARK, 1));
}
static int width(const char *s, int k) { int n = 0; while (s[n]) n++; return n * 6 * k - k; }
static void centre(const char *s, int y, int k, int ramp, int s0, int s1) { text(s, (W - width(s, k)) / 2, y, k, ramp, s0, s1); }
static char *number(int v) { static char b[8]; int i = 7; b[7] = 0; do { b[--i] = (char)('0' + v % 10); v /= 10; } while (v && i); return b + i; }
static void box(int x0, int y0, int x1, int y1, int c) {   /* four dots per store where possible */
  u32 q = (u32)c * 0x01010101u; for (int y = y0; y < y1; y++) { u8 *o = screen + y * W + x0, *e = screen + y * W + x1; while (o < e && ((u32)o & 3)) *o++ = (u8)c; for (; o + 4 <= e; o += 4) *(u32 *)o = q; while (o < e) *o++ = (u8)c; } }

/* ---------- picture of the room */
static int lamp_at(int x, int y) { int a = x >> 13, b = y >> 13; return (a < 0 || b < 0 || a >= MW * 8 || b >= MH * 8) ? 5 : light[b][a]; }
static void room(int px, int py, int ang, int hy) {   /* hy: small bob of the horizon */
  int dx = sine[(ang + 256) & 1023], dy = sine[ang & 1023], cx = mul(-dy, 43690), cy = mul(dx, 43690), mid = VH / 2 + hy, near = VH;
  static int from[W], to[W]; static u8 *wall[W]; static const u8 *wl[W]; static u8 wx[W]; static short low[W / 4]; static int hh[W];
  for (int s = 0; s < W; s++) {
    int k = (2 * s - W) * (F1 / W), rx = dx + mul(cx, k), ry = dy + mul(cy, k), mx = px >> 16, my = py >> 16, side = 0;
    u32 ax = (u32)iabs(rx), ay = (u32)iabs(ry); int ex = ax < 64 ? 0x3ffffff : (int)(0xffffffffu / ax), ey = ay < 64 ? 0x3ffffff : (int)(0xffffffffu / ay);
    int fx = px & 65535, fy = py & 65535, tx = mul(ex, rx < 0 ? fx : F1 - fx), ty = mul(ey, ry < 0 ? fy : F1 - fy), sx = rx < 0 ? -1 : 1, sy = ry < 0 ? -1 : 1;
    do { if (tx < ty) { tx += ex; mx += sx; side = 0; } else { ty += ey; my += sy; side = 1; } } while (!solid(mx, my));
    int d = side ? ty - ey : tx - ex; if (d < 4096) d = 4096;
    int wx_ = px + mul(d, rx), wy_ = py + mul(d, ry), u = ((side ? wx_ : wy_) & 65535) >> 10; if (side ? ry < 0 : rx > 0) u = 63 - u; if (side ? ry > 0 : rx > 0) u = 63 - u;
    int h = (int)((u32)(VH * 1.08 * F1) / (u32)d); depth[s] = d; hh[s] = h;
    int q = lamp_at(side ? wx_ : wx_ - sx * 9000, side ? wy_ - sy * 9000 : wy_), l = (q & 63) * 5 / 4 - (d >> 17) - side * 2 + flash / 2; char c = map[my][mx]; if (c == 'Y') l = 15; if (c == 'C') l += 2;
    int t = c == '#' || c == 'X' ? 0 : c == 'C' ? 1 : c == 'P' ? 2 : c == 'Y' ? 3 : 4;
    wall[s] = tex[t]; wl[s] = shade[lim(l, 3, 16) + (q & 64 && c != 'C' ? 17 : 0)]; wx[s] = (u8)u;
    int a = mid - h / 2, b = a + h; from[s] = a < 0 ? 0 : a; to[s] = b > VH ? VH : b; if (h / 2 < near) near = h / 2;
    if (!(s & 3) || h / 2 < low[s >> 2]) low[s >> 2] = (short)lim(h / 2, 0, 32000);
  }
  /* floor and ceiling, row by row; a bright lamp strip runs along the ceiling */
  int r0x = dx - cx, r0y = dy - cy, r1x = dx + cx, r1y = dy + cy;
  for (int y = 0; y < VH; y++) {
    int p = y - mid, up = p < 0; if (up) p = -p; if (p < near - 2 || p == 0) { if (p == 0) memset(screen + y * W, C(DARK, 1), W); continue; }
    int rd = (int)(VH * 1.08 / 2 * F1) / p, qx = px + mul(rd, r0x), qy = py + mul(rd, r0y), ix = mul(rd, r1x - r0x) / W, iy = mul(rd, r1y - r0y) / W, far = rd >> 17; u8 *o = screen + y * W; const u8 *tx = tex[5], *sh = shade[lim(9 - far, 3, 16)]; u8 strip = (u8)C(WARM, 15 - (far > 3 ? 3 : far));
    /* four dots at a time: light is looked up once, dots hidden behind walls are left out */
#define FLOOR(i) o[i] = sh[tx[(qy >> 10 & 63) * N + (qx >> 10 & 63)]]; qx += ix; qy += iy;
#define CEIL(i) { int lx = qx >> 10 & 63, ly = qy >> 10 & 127; o[i] = (ly >= 54 && ly < 74 && lx > 6 && lx < 58) ? strip : sh[tx[(ly & 63) * N + lx]]; qx += ix; qy += iy; }
    for (int c = 0; c < W / 4; c++, o += 4) {
      if (low[c] > p + 1) { qx += 4 * ix; qy += 4 * iy; continue; }
      if (up) { CEIL(0) CEIL(1) CEIL(2) CEIL(3) }
      else { u32 a = (u32)qx >> 13, b = (u32)qy >> 13; int q = a < MW * 8 && b < MH * 8 ? light[b][a] : 2, l = (q & 63) - far; if (l < 2) l = 2; if (q & 64) l += 17; sh = shade[l]; FLOOR(0) FLOOR(1) FLOOR(2) FLOOR(3) }
    }
  }
  for (int s = 0; s < W; s++) {
    int h = hh[s], a = mid - h / 2, st = (N << 16) / h, v = (from[s] - a) * st; const u8 *sh = wl[s], *t = wall[s] + wx[s]; u8 *o = screen + from[s] * W + s;
    for (int y = from[s]; y < to[s]; y++, o += W, v += st) *o = sh[t[(v >> 16 & 63) * N]];
  }
}
/* a flat picture that always faces the player; size and height in 1/65536 tiles */
static void sprite(const u8 *pic, int x, int y, int px, int py, int ang, int size, int z, int glow, int hy) {
  int dx = sine[(ang + 256) & 1023], dy = sine[ang & 1023], ox = x - px, oy = y - py, d = mul(ox, dx) + mul(oy, dy), sd = mul(oy, dx) - mul(ox, dy);
  if (d < 14000) return;
  int full = (int)((u32)(VH * 1.08 * F1) / (u32)d), h = mul(full, size), w = h * 6 / 5 , sx = W / 2 + (int)((s64)sd * (W * 3 / 4) / d); if (h < 2 || h > 900) return;
  int y1 = VH / 2 + hy + full / 2 - mul(full, z), y0 = y1 - h, x0 = sx - w / 2, q = lamp_at(x, y); const u8 *sh = shade[glow ? 16 : lim((q & 63) * 5 / 4 - (d >> 17) + 2 + flash / 2, 6, 16)];
  int st = (N << 16) / h, sw = (N << 16) / w;
  for (int s = lim(x0, 0, W), e = lim(x0 + w, 0, W); s < e; s++) if (depth[s] > d) {
    const u8 *t = pic + ((s - x0) * sw >> 16); int a = y0 < 0 ? 0 : y0, b = y1 > VH ? VH : y1, v = (a - y0) * st; u8 *o = screen + a * W + s;
    for (int n = a; n < b; n++, o += W, v += st) { u8 c = t[(v >> 16) * N]; if (c) *o = sh[c]; }
  }
}

/* ---------- rules */
static int sees(int x, int y) {        /* free line between a creature and the player */
  int dx = state.x - x, dy = state.y - y, n = (iabs(dx) > iabs(dy) ? iabs(dx) : iabs(dy)) / 8192 + 1; dx /= n; dy /= n;
  for (int i = 0; i < n; i++) { if (solid(x >> 16, y >> 16)) return 0; x += dx; y += dy; } return 1;
}
static int blocked(int x, int y, int r) { return solid((x - r) >> 16, (y - r) >> 16) || solid((x + r) >> 16, (y - r) >> 16) || solid((x - r) >> 16, (y + r) >> 16) || solid((x + r) >> 16, (y + r) >> 16); }
static void step(int *x, int *y, int dx, int dy, int r) { if (!blocked(*x + dx, *y, r)) *x += dx; if (!blocked(*x, *y + dy, r)) *y += dy; }
static void ways(void) {               /* number of steps to the player from every tile */
  static u8 qx[MW * MH], qy[MW * MH]; int a = 0, b = 0; memset(flow, 255, sizeof flow);
  qx[b] = (u8)(state.x >> 16); qy[b++] = (u8)(state.y >> 16); flow[qy[0]][qx[0]] = 0;
  while (a < b) { int x = qx[a], y = qy[a++], d = flow[y][x] + 1; static const signed char o[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
    for (int i = 0; i < 4; i++) { int u = x + o[i][0], v = y + o[i][1]; if (!solid(u, v) && flow[v][u] == 255) { flow[v][u] = (u8)d; qx[b] = (u8)u; qy[b++] = (u8)v; } } }
}
static void begin(void) {
  state.x = F1 * 39 / 4; state.y = F1 * 23 / 2; state.angle = 756; state.hp = 100; state.nfoes = FOES; cool = flash = hurt = bob = 0; seed = seed * 3 + TIME + 1; if (!seed) seed = 9;
  for (int i = 0; i < FOES; i++) { struct foe *f = &state.foe[i]; f->x = home[i][0] * (F1 / 2); f->y = home[i][1] * (F1 / 2); f->hp = 3; f->mode = SLEEP; f->t = 0; f->seen = 0; f->wait = 120 + ((i * 5) & 7) * 150; f->wob = (int)(rnd() & 1023); }
  for (int i = 0; i < SHOTS; i++) shot[i].on = 0;
  state.phase = PLAY; phase_t = 0;
}
static void damage(int n) { state.hp -= n; hurt = 24; if (state.hp <= 0) { state.hp = 0; state.phase = LOSE; phase_t = 0; } }
static void fire(void) {
  struct foe *best = 0; int bd = 0x7fffffff, dx = cosine[state.angle & 1023], dy = sine[state.angle & 1023]; cool = 19; flash = 8;
  for (int i = 0; i < FOES; i++) { struct foe *f = &state.foe[i]; if (f->hp <= 0 || !sees(f->x, f->y)) continue;
    int ox = f->x - state.x, oy = f->y - state.y, d = mul(ox, dx) + mul(oy, dy), s = mul(oy, dx) - mul(ox, dy); if (d > 0 && iabs(s) < 26000 && d < bd) { bd = d; best = f; } }
  if (best) { best->hp--; best->t = 0; best->mode = best->hp > 0 ? HURT : DYING; step(&best->x, &best->y, dx / 6, dy / 6, 18000); }
}
static void think(struct foe *f, int i) {
  f->t++; f->wob += 9;
  if (f->hp > 0) { f->seen = sees(f->x, f->y); if (f->wait > 0) f->wait--; }
  int ox = state.x - f->x, oy = state.y - f->y, d = root((u32)((ox >> 8) * (ox >> 8) + (oy >> 8) * (oy >> 8))) << 8; if (d < 256) d = 256;
  switch (f->mode) {
    case SLEEP: if ((f->seen && f->wait < ((i * 5) & 7) * 150) || !f->wait) { f->mode = CHASE; f->wait = 60 + (int)(rnd() % 120); } break;
    case CHASE: {
      int tx = state.x, ty = state.y;
      if (!f->seen) { int x = f->x >> 16, y = f->y >> 16, b = flow[y][x], bx = x, by = y;
        if (flow[y][x + 1] < b) { b = flow[y][x + 1]; bx = x + 1; by = y; } if (flow[y][x - 1] < b) { b = flow[y][x - 1]; bx = x - 1; by = y; }
        if (flow[y + 1][x] < b) { b = flow[y + 1][x]; bx = x; by = y + 1; } if (flow[y - 1][x] < b) { bx = x; by = y - 1; }
        tx = bx * F1 + F1 / 2; ty = by * F1 + F1 / 2; }
      int vx = tx - f->x, vy = ty - f->y, n = (root((u32)((vx >> 8) * (vx >> 8) + (vy >> 8) * (vy >> 8))) << 8) + 256, sway = f->seen ? sine[f->wob & 1023] / 90 : 0;
      int ux = (int)((s64)vx * 1500 / n), uy = (int)((s64)vy * 1500 / n), wx = (int)((s64)vy * sway / n), wy = (int)((s64)-vx * sway / n);
      for (int k = 0; k < FOES; k++) { struct foe *g = &state.foe[k]; if (g == f || g->hp <= 0) continue; int a = f->x - g->x, b = f->y - g->y; if (iabs(a) + iabs(b) < 52000) { ux += a > 0 ? 500 : -500; uy += b > 0 ? 500 : -500; } }
      if (d > 60000) step(&f->x, &f->y, ux + wx, uy + wy, 18000);
      if (f->seen && !f->wait) { f->mode = SPIT; f->t = 0; }
    } break;
    case SPIT:
      if (f->t == 24) { f->wait = 150 + (int)(rnd() % 150);
        if (d < 80000) damage(5);
        else for (int k = 0; k < SHOTS; k++) if (!shot[k].on) { shot[k].on = 160; shot[k].x = f->x; shot[k].y = f->y; shot[k].dx = (int)((s64)ox * 4800 / d); shot[k].dy = (int)((s64)oy * 4800 / d); break; } }
      if (f->t > 36) f->mode = CHASE; break;
    case HURT: if (f->t > 12) f->mode = CHASE; break;
    case DYING: if (f->t > 34) { f->mode = GONE; if (!--state.nfoes && state.phase == PLAY) { state.phase = WIN; phase_t = 0; } } break;
  }
}
static void play(u32 k) {
  int turn = (k & RIGHT ? 1 : 0) - (k & LEFT ? 1 : 0), go = (k & UP ? 1 : 0) - (k & DOWN ? 1 : 0), side = (k & SRIGHT ? 1 : 0) - (k & SLEFT ? 1 : 0); static int hold;
  hold = turn ? hold + 1 : 0; state.angle = (state.angle + turn * (hold < 10 ? 3 : 7)) & 1023;
  int c = cosine[state.angle], s = sine[state.angle], v = go * 3300, w = side * 2700; walk = go || side; if (walk) bob += 14;
  step(&state.x, &state.y, mul(c, v) - mul(s, w), mul(s, v) + mul(c, w), 16000);
  if (cool) cool--; if (k & FIRE && !cool) fire();
  if (!(tick & 7)) ways();
  for (int i = 0; i < FOES; i++) think(&state.foe[i], i);
  for (int i = 0; i < SHOTS; i++) if (shot[i].on) { shot[i].on--; shot[i].x += shot[i].dx; shot[i].y += shot[i].dy;
    if (solid(shot[i].x >> 16, shot[i].y >> 16)) shot[i].on = 0; else if (iabs(shot[i].x - state.x) < 17000 && iabs(shot[i].y - state.y) < 17000) { shot[i].on = 0; damage(5); } }
}

/* ---------- one finished picture */
static void bar(void) {
  for (int y = VH; y < H; y++) box(0, y, W, y + 1, C(DARK, y == VH ? 10 : y == VH + 1 ? 7 : y == H - 1 ? 1 : 3 + (hash(3, y) >> 7)));
  text("YIELD", 12, VH + 7, 1, STEEL, 14, 9); int c = state.hp > 50 ? GREEN : state.hp > 25 ? YELLOW : RED;
  box(12, VH + 18, 114, VH + 26, C(DARK, 0)); for (int y = 0; y < 6; y++) for (int x = 0; x < state.hp; x++) screen[(VH + 19 + y) * W + 13 + x] = (u8)C(c, x % 5 == 4 ? 4 : 13 - y);
  char *n = number(state.hp); text(n, 124, VH + 10, 2, c, 15, 8); text("%", 126 + width(n, 2), VH + 10, 2, c, 15, 8);
  text("DUST LEFT", 204, VH + 7, 1, STEEL, 14, 9);
  for (int i = 0; i < FOES; i++) { int on = 0; for (int j = 0, a = 0; j < FOES; j++) if (state.foe[j].hp > 0 && a++ == i) on = 1; box(204 + i * 13, VH + 18, 214 + i * 13, VH + 26, on ? C(DUST, 11) : C(DARK, 1)); if (on) box(207 + i * 13, VH + 20, 211 + i * 13, VH + 24, C(ORANGE, 13)); }
}
static void draw(void) {
  int hy = walk ? sine[bob & 1023] >> 15 : 0, px = state.x, py = state.y, an = state.angle;
  if (state.phase == TITLE) { an = (tick * 2 / 3) & 1023; px = F1 * 6; py = F1 * 17 / 2; hy = 0; }
  colours(state.phase == LOSE ? lim(phase_t / 3, 0, 12) : hurt / 2);
  room(px, py, an, hy);
  /* creatures from far to near */
  int order[FOES], dist[FOES];
  for (int i = 0; i < FOES; i++) { int a = (state.foe[i].x - px) >> 8, b = (state.foe[i].y - py) >> 8, d = a * a + b * b, j = i; while (j && dist[j - 1] < d) { dist[j] = dist[j - 1]; order[j] = order[j - 1]; j--; } dist[j] = d; order[j] = i; }
  for (int k = 0; k < FOES; k++) { struct foe *f = &state.foe[order[k]]; if (f->mode == GONE) continue;
    int fr = f->mode == DYING ? 4 + lim(f->t / 9, 0, 3) : f->mode == HURT ? 3 : f->mode == SPIT ? 2 : (tick / 14 + order[k]) & 1;
    sprite(art[fr], f->x, f->y, px, py, an, 46000, 9000 + (sine[f->wob & 1023] >> 4), 0, hy); }
  for (int i = 0; i < SHOTS; i++) if (shot[i].on) sprite(art[2], shot[i].x, shot[i].y, px, py, an, 11000, 24000, 1, hy);
  if (state.phase == WIN || state.phase == LOSE) { const u8 *sh = shade[lim(13 - phase_t / 6, 5, 13)]; for (int i = 0; i < W * VH; i++) screen[i] = sh[screen[i]]; }
  if (state.phase == TITLE) {
    centre("mooD", 22, 10, ORANGE, 15, 9); centre("A DUST PROBLEM IN THE CLEAN ROOM", 104, 1, WARM, 14, 11);
    if (tick / 32 & 1) centre("PRESS FIRE", 126, 2, WARM, 15, 9);
  } else {
    int gx = (W - 112) / 2 + (walk ? sine[(bob / 2) & 1023] >> 13 : 0), gy = VH - 66 + (walk ? iabs(sine[(bob / 2 + 256) & 1023]) >> 14 : 0) + (cool > 8 ? (cool - 8) : 0) + (state.phase == PLAY ? 0 : phase_t);
    if (flash) for (int j = -22; j <= 22; j++) for (int i = -30; i <= 30; i++) { int r = i * i * 5 / 9 + j * j, q = hash(i / 3 + tick, j / 3) & 127, y = gy + 4 + j, x = gx + 56 + i; if (r + q < 40 * flash + 100 && y > 0 && y < VH) screen[y * W + x] = (u8)(r < 80 ? C(WARM, 15) : C(TEAL, lim(15 - r / 50, 6, 15))); }
    for (int y = 0; y < 72 && gy + y < VH; y++) for (int x = 0; x < 112; x++) { u8 c = gun[y * 112 + x]; if (c) screen[(gy + y) * W + gx + x] = c; }
    if (state.phase == PLAY) { int c = C(WARM, 15), m = VH / 2 + hy; for (int i = 3; i < 6; i++) { screen[m * W + W / 2 + i] = screen[m * W + W / 2 - i] = (u8)c; screen[(m + i) * W + W / 2] = screen[(m - i) * W + W / 2] = (u8)c; }
      if (phase_t < 170) { for (int y = 19; y < 36; y++) for (int x = 86; x < 234; x++) screen[y * W + x] = shade[4][screen[y * W + x]]; } if (phase_t < 170) centre("BLOW AWAY ALL THE DUST", 24, 1, WARM, 15, 11); }
    if (state.phase == WIN) { centre("CLEAN", 34, 7, GREEN, 15, 9); centre("THE CHIPS ARE SAFE", 96, 1, WARM, 15, 12); }
    if (state.phase == LOSE) { centre("DUSTED", 34, 7, RED, 15, 9); centre("NO CHIP LEFT THE ROOM", 96, 1, WARM, 15, 12); }
    if (state.phase != PLAY && phase_t > 60 && tick / 32 & 1) centre("PRESS FIRE", 116, 2, WARM, 15, 9);
  }
  bar();
}

int main(void) {
  /* sine table by turning a vector 1/1024 of a circle at a time, in 2.30 numbers */
  { int c = 1 << 30, s = 0; const int cd = 1073721611, sd = 6588356; for (int i = 0; i < 1280; i++) { sine[i] = (s + (1 << 13)) >> 14; int n = (int)(((s64)c * cd - (s64)s * sd) >> 30); s = (int)(((s64)s * cd + (s64)c * sd) >> 30); c = n; } }
  textures(); creature(); blower(); bake(); begin(); state.phase = TITLE;
  u32 last = TIME; int fired = 1;
  for (;;) {
    u32 k = KEYS, now = TIME; int steps = 0;
    while ((int)(now - last) >= 16 && steps < 8) { last += steps % 3 == 2 ? 18 : 16; steps++; tick++; phase_t++; if (flash) flash--; if (hurt) hurt--;
      if (state.phase == PLAY) play(k);
      else { walk = 0; if (state.phase != TITLE) for (int i = 0; i < FOES; i++) if (state.foe[i].mode == DYING) think(&state.foe[i], i);
        if (k & START || (k & FIRE && !fired && (state.phase == TITLE || phase_t > 60))) { begin(); } }
      fired = (k & FIRE) != 0; }
    if (steps == 8) last = now;
    draw(); SHOW = 1;
  }
}
