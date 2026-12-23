/* The processor: RISC-V RV32IM, one instruction after the other, compiled to WebAssembly.
   It knows nothing about the game. RAM starts at address 0; devices at 0x10000000:
   +0 buttons, +4 milliseconds, +8 "picture finished". */
typedef unsigned char u8; typedef unsigned int u32; typedef int i32; typedef long long s64; typedef unsigned long long u64;
#define RAM (512 * 1024)
#define IO 0x10000000u
#define CODE 16384                  /* most instructions a program may have */
#define API(n) __attribute__((export_name(#n))) n

enum { BAD, LI, JAL, JALR, BEQ, BNE, BLT, BGE, BLTU, BGEU, LB, LH, LW, LBU, LHU, SB, SH, SW, ADDI, SLTI, SLTIU, XORI, ORI, ANDI, SLLI, SRLI, SRAI,
       ADD, SUB, SLL, SLT, SLTU, XOR, SRL, SRA, OR, AND, MUL, MULH, MULHSU, MULHU, DIV, DIVU, REM, REMU, FENCE };
enum { FINE, ILLEGAL, BAD_READ, BAD_WRITE, BAD_JUMP };

u8 ram[RAM] __attribute__((aligned(16)));
static struct { u8 op, rd, a, b; i32 imm; } prog[CODE];
i32 x[33]; u32 pc, words, keys, time_ms, trap;   /* x[32] swallows writes to x0 */
#pragma GCC diagnostic ignored "-Wcast-align"
#define M32(p) (*(i32 *)(ram + (p)))
#define M16(p) (*(short *)(ram + (p)))

void *API(ram_at)(void) { return ram; }
void *API(regs_at)(void) { return x; }
void API(set)(u32 k, u32 t) { keys = k; time_ms = t; }
void API(jump)(u32 to) { pc = to; trap = 0; }
u32 API(get_pc)(void) { return pc; }
u32 API(get_trap)(void) { return trap; }

/* takes every instruction apart once, before the start */
void API(load)(void) {
  static const u8 br[8] = { BEQ, BNE, BAD, BAD, BLT, BGE, BLTU, BGEU }, ld[8] = { LB, LH, LW, BAD, LBU, LHU, BAD, BAD }, st[8] = { SB, SH, SW },
    im[8] = { ADDI, SLLI, SLTI, SLTIU, XORI, SRLI, ORI, ANDI }, rr[8] = { ADD, SLL, SLT, SLTU, XOR, SRL, OR, AND };
  words = (u32)M32(8) / 4; if (words > CODE) words = CODE;
  for (u32 i = 0; i < words; i++) {
    u32 w = (u32)M32(i * 4), f3 = w >> 12 & 7, f7 = w >> 25, op = BAD; i32 s = (i32)w, m = s >> 20, rd = w >> 7 & 31, at = (i32)i * 4; if (!rd) rd = 32;
    switch (w & 127) {
      case 0x37: op = LI; m = (i32)(w & 0xfffff000); break;
      case 0x17: op = LI; m = at + (i32)(w & 0xfffff000); break;
      case 0x6f: op = JAL; m = at + (i32)((u32)(s >> 31) << 20 | (w & 0xff000) | (w >> 9 & 0x800) | (w >> 20 & 0x7fe)); break;
      case 0x67: op = f3 ? BAD : JALR; break;
      case 0x63: op = br[f3]; m = at + (i32)((u32)(s >> 31) << 12 | (w << 4 & 0x800) | (w >> 20 & 0x7e0) | (w >> 7 & 0x1e)); break;
      case 0x03: op = ld[f3]; break;
      case 0x23: op = st[f3]; m = (i32)((u32)(s >> 25) << 5 | (w >> 7 & 31)); break;
      case 0x13: op = im[f3]; if (f3 == 1) { if (f7) op = BAD; m &= 31; } if (f3 == 5) { op = f7 == 0 ? SRLI : f7 == 32 ? SRAI : BAD; m &= 31; } break;
      case 0x33: op = f7 == 1 ? MUL + f3 : f7 == 0 ? rr[f3] : f7 == 32 && f3 == 0 ? SUB : f7 == 32 && f3 == 5 ? SRA : BAD; break;
      case 0x0f: op = FENCE; break;
    }
    prog[i].op = (u8)op; prog[i].rd = (u8)rd; prog[i].a = w >> 15 & 31; prog[i].b = w >> 20 & 31; prog[i].imm = m;
  }
}

/* runs until "picture finished" or until the budget is used up; returns instructions done, negative if a picture is ready */
i32 API(run)(i32 budget) {
  u32 i = pc >> 2, end = words * 4, n = words, t; i32 left = budget, done = 0;
  if (trap) return 0;
#define STOP(why) { trap = why; goto out; }
#define GO(to) { i = (u32)(to) >> 2; continue; }
  while (left > 0) {
    left--;
    if (i >= n) STOP(BAD_JUMP)
    const i32 a = x[prog[i].a], b = x[prog[i].b], m = prog[i].imm; i32 *d = &x[prog[i].rd];
    switch (prog[i].op) {
      case LI: *d = m; break;
      case JAL: *d = (i32)(i * 4 + 4); GO(m)
      case JALR: t = (u32)(a + m) & ~1u; if (t & 2) STOP(BAD_JUMP) *d = (i32)(i * 4 + 4); GO(t)
      case BEQ: if (a == b) GO(m) break;
      case BNE: if (a != b) GO(m) break;
      case BLT: if (a < b) GO(m) break;
      case BGE: if (a >= b) GO(m) break;
      case BLTU: if ((u32)a < (u32)b) GO(m) break;
      case BGEU: if ((u32)a >= (u32)b) GO(m) break;
      case LB: t = (u32)(a + m); if (t >= RAM) STOP(BAD_READ) *d = (signed char)ram[t]; break;
      case LBU: t = (u32)(a + m); if (t >= RAM) STOP(BAD_READ) *d = ram[t]; break;
      case LH: t = (u32)(a + m); if (t >= RAM || t & 1) STOP(BAD_READ) *d = M16(t); break;
      case LHU: t = (u32)(a + m); if (t >= RAM || t & 1) STOP(BAD_READ) *d = (unsigned short)M16(t); break;
      case LW: t = (u32)(a + m); if (t < RAM && !(t & 3)) *d = M32(t); else if (t == IO) *d = (i32)keys; else if (t == IO + 4) *d = (i32)time_ms; else STOP(BAD_READ) break;
      case SB: t = (u32)(a + m); if (t >= RAM || t < end) STOP(BAD_WRITE) ram[t] = (u8)b; break;
      case SH: t = (u32)(a + m); if (t >= RAM || t < end || t & 1) STOP(BAD_WRITE) M16(t) = (short)b; break;
      case SW: t = (u32)(a + m); if (t < RAM && t >= end && !(t & 3)) M32(t) = b; else if (t == IO + 8) { done = 1; i++; goto out; } else STOP(BAD_WRITE) break;
      case ADDI: *d = (i32)((u32)a + (u32)m); break;
      case SLTI: *d = a < m; break;
      case SLTIU: *d = (u32)a < (u32)m; break;
      case XORI: *d = a ^ m; break;
      case ORI: *d = a | m; break;
      case ANDI: *d = a & m; break;
      case SLLI: *d = (i32)((u32)a << (m & 31)); break;
      case SRLI: *d = (i32)((u32)a >> (m & 31)); break;
      case SRAI: *d = a >> (m & 31); break;
      case ADD: *d = (i32)((u32)a + (u32)b); break;
      case SUB: *d = (i32)((u32)a - (u32)b); break;
      case SLL: *d = (i32)((u32)a << (b & 31)); break;
      case SLT: *d = a < b; break;
      case SLTU: *d = (u32)a < (u32)b; break;
      case XOR: *d = a ^ b; break;
      case SRL: *d = (i32)((u32)a >> (b & 31)); break;
      case SRA: *d = a >> (b & 31); break;
      case OR: *d = a | b; break;
      case AND: *d = a & b; break;
      case MUL: *d = (i32)((u32)a * (u32)b); break;
      case MULH: *d = (i32)(((s64)a * b) >> 32); break;
      case MULHSU: *d = (i32)(((s64)a * (s64)(u32)b) >> 32); break;
      case MULHU: *d = (i32)(((u64)(u32)a * (u32)b) >> 32); break;
      case DIV: *d = !b ? -1 : b == -1 ? (i32)(0u - (u32)a) : a / b; break;
      case DIVU: *d = !b ? -1 : (i32)((u32)a / (u32)b); break;
      case REM: *d = !b ? a : b == -1 ? 0 : a % b; break;
      case REMU: *d = !b ? a : (i32)((u32)a % (u32)b); break;
      case FENCE: break;
      default: STOP(ILLEGAL)
    }
    i++;
  }
out:
  pc = i * 4;
  return done ? -(budget - left) : budget - left;
}
