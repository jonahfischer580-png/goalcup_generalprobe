// A small RISC-V processor (RV32IM) as a plain interpreter. It knows nothing about the game:
// it reads instructions from memory, one after the other, exactly as they were compiled.
// Memory: RAM from address 0. Devices from 0x10000000: +0 buttons, +4 milliseconds, +8 "picture finished".
export const RAM = 512 * 1024, IO = 0x10000000;

const OP = Object.fromEntries(['LI', 'JAL', 'JALR', 'BEQ', 'BNE', 'BLT', 'BGE', 'BLTU', 'BGEU', 'LB', 'LH', 'LW', 'LBU', 'LHU', 'SB', 'SH', 'SW',
  'ADDI', 'SLTI', 'SLTIU', 'XORI', 'ORI', 'ANDI', 'SLLI', 'SRLI', 'SRAI', 'ADD', 'SUB', 'SLL', 'SLT', 'SLTU', 'XOR', 'SRL', 'SRA', 'OR', 'AND',
  'MUL', 'MULH', 'MULHSU', 'MULHU', 'DIV', 'DIVU', 'REM', 'REMU', 'FENCE'].map((n, i) => [n, i + 1]));

function decode(w, pc) { // -> [op, rd, rs1, rs2, imm]; op 0 is an illegal instruction
  const rd = (w >>> 7 & 31) || 32, a = w >>> 15 & 31, b = w >>> 20 & 31, f3 = w >>> 12 & 7, f7 = w >>> 25, i = w >> 20; // writes to x0 go to a spare slot
  switch (w & 127) {
    case 0x37: return [OP.LI, rd, 0, 0, w & 0xfffff000];
    case 0x17: return [OP.LI, rd, 0, 0, pc + (w & 0xfffff000) | 0];
    case 0x6f: return [OP.JAL, rd, 0, 0, pc + ((w >> 31 << 20) | (w & 0xff000) | (w >>> 9 & 0x800) | (w >>> 20 & 0x7fe)) | 0];
    case 0x67: return f3 ? [0] : [OP.JALR, rd, a, 0, i];
    case 0x63: return [[OP.BEQ, OP.BNE, 0, 0, OP.BLT, OP.BGE, OP.BLTU, OP.BGEU][f3], 32, a, b, pc + ((w >> 31 << 12) | (w << 4 & 0x800) | (w >>> 20 & 0x7e0) | (w >>> 7 & 0x1e)) | 0];
    case 0x03: return [[OP.LB, OP.LH, OP.LW, 0, OP.LBU, OP.LHU, 0, 0][f3], rd, a, 0, i];
    case 0x23: return [[OP.SB, OP.SH, OP.SW, 0, 0, 0, 0, 0][f3], 32, a, b, (w >> 25 << 5) | (w >>> 7 & 31)];
    case 0x13:
      if (f3 === 1) return [f7 ? 0 : OP.SLLI, rd, a, 0, b];
      if (f3 === 5) return [f7 === 0 ? OP.SRLI : f7 === 32 ? OP.SRAI : 0, rd, a, 0, b];
      return [[OP.ADDI, 0, OP.SLTI, OP.SLTIU, OP.XORI, 0, OP.ORI, OP.ANDI][f3], rd, a, 0, i];
    case 0x33:
      if (f7 === 1) return [OP.MUL + f3, rd, a, b, 0];
      if (f7 === 32) return [f3 === 0 ? OP.SUB : f3 === 5 ? OP.SRA : 0, rd, a, b, 0];
      return [f7 ? 0 : [OP.ADD, OP.SLL, OP.SLT, OP.SLTU, OP.XOR, OP.SRL, OP.OR, OP.AND][f3], rd, a, b, 0];
    case 0x0f: return [OP.FENCE, 32, 0, 0, 0];
  }
  return [0];
}

function mulhu(a, b) {
  const a0 = a & 0xffff, a1 = a >>> 16, b0 = b & 0xffff, b1 = b >>> 16;
  const u = a1 * b0 + ((a0 * b0) >>> 16), v = a0 * b1 + (u & 0xffff);
  return a1 * b1 + Math.floor(u / 65536) + Math.floor(v / 65536) | 0;
}

export class CPU {
  constructor(image) {
    this.buf = new ArrayBuffer(RAM); this.u8 = new Uint8Array(this.buf); this.u8.set(image);
    this.i8 = new Int8Array(this.buf); this.i16 = new Int16Array(this.buf); this.u16 = new Uint16Array(this.buf); this.i32 = new Int32Array(this.buf);
    this.x = new Int32Array(33); this.pc = 0; this.count = 0; this.frames = 0; this.trap = null;
    this.keys = 0; this.time = 0;
    const n = this.words = this.i32[2] >> 2; // word 2 of the image says where the code ends
    this.op = new Uint8Array(n); this.rd = new Uint8Array(n); this.a = new Uint8Array(n); this.b = new Uint8Array(n); this.imm = new Int32Array(n);
    for (let i = 0; i < n; i++) { const d = decode(this.i32[i], i * 4); this.op[i] = d[0]; this.rd[i] = d[1]; this.a[i] = d[2]; this.b[i] = d[3]; this.imm[i] = d[4]; }
  }

  input(addr) { return addr === IO ? this.keys : addr === IO + 4 ? this.time : 0; }
  fail(why, pc) { this.trap = `${why} at 0x${pc.toString(16)}`; }

  // runs until the program says "picture finished" (true) or the budget is used up (false)
  run(budget) {
    if (this.trap) return false;
    const { x, op, rd, a: ra, b: rb, imm, i8, u8, i16, u16, i32, words } = this, codeEnd = words * 4;
    let i = this.pc >> 2, left = budget, done = false, t = 0;
    loop: while (left > 0) {
      left--;
      if (i >= words || i < 0) { this.fail('jump outside the code', i * 4); break; }
      const d = rd[i], a = x[ra[i]], b = x[rb[i]], m = imm[i];
      switch (op[i]) {
        case 1: x[d] = m; break;
        case 2: x[d] = i * 4 + 4; i = m >> 2; continue;
        case 3: t = a + m; if (t & 3) { this.fail('misaligned jump', i * 4); break loop; } x[d] = i * 4 + 4; i = t >> 2; continue;
        case 4: if (a === b) { i = m >> 2; continue; } break;
        case 5: if (a !== b) { i = m >> 2; continue; } break;
        case 6: if (a < b) { i = m >> 2; continue; } break;
        case 7: if (a >= b) { i = m >> 2; continue; } break;
        case 8: if ((a >>> 0) < (b >>> 0)) { i = m >> 2; continue; } break;
        case 9: if ((a >>> 0) >= (b >>> 0)) { i = m >> 2; continue; } break;
        case 10: t = a + m; if (t >>> 0 >= RAM) { this.fail('bad read', i * 4); break loop; } x[d] = i8[t]; break;
        case 11: t = a + m; if (t >>> 0 >= RAM || t & 1) { this.fail('bad read', i * 4); break loop; } x[d] = i16[t >> 1]; break;
        case 12: t = a + m; if (t >>> 0 >= RAM || t & 3) { if (t < IO || t > IO + 8 || t & 3) { this.fail('bad read', i * 4); break loop; } x[d] = this.input(t); } else x[d] = i32[t >> 2]; break;
        case 13: t = a + m; if (t >>> 0 >= RAM) { this.fail('bad read', i * 4); break loop; } x[d] = u8[t]; break;
        case 14: t = a + m; if (t >>> 0 >= RAM || t & 1) { this.fail('bad read', i * 4); break loop; } x[d] = u16[t >> 1]; break;
        case 15: t = a + m; if (t >>> 0 >= RAM || t < codeEnd) { this.fail('bad write', i * 4); break loop; } u8[t] = b; break;
        case 16: t = a + m; if (t >>> 0 >= RAM || t < codeEnd || t & 1) { this.fail('bad write', i * 4); break loop; } i16[t >> 1] = b; break;
        case 17: t = a + m;
          if (t >>> 0 < RAM && t >= codeEnd && !(t & 3)) { i32[t >> 2] = b; break; }
          if (t === IO + 8) { this.frames++; done = true; i++; break loop; }
          this.fail('bad write', i * 4); break loop;
        case 18: x[d] = a + m; break;
        case 19: x[d] = a < m ? 1 : 0; break;
        case 20: x[d] = (a >>> 0) < (m >>> 0) ? 1 : 0; break;
        case 21: x[d] = a ^ m; break;
        case 22: x[d] = a | m; break;
        case 23: x[d] = a & m; break;
        case 24: x[d] = a << m; break;
        case 25: x[d] = a >>> m; break;
        case 26: x[d] = a >> m; break;
        case 27: x[d] = a + b; break;
        case 28: x[d] = a - b; break;
        case 29: x[d] = a << b; break;
        case 30: x[d] = a < b ? 1 : 0; break;
        case 31: x[d] = (a >>> 0) < (b >>> 0) ? 1 : 0; break;
        case 32: x[d] = a ^ b; break;
        case 33: x[d] = a >>> b; break;
        case 34: x[d] = a >> b; break;
        case 35: x[d] = a | b; break;
        case 36: x[d] = a & b; break;
        case 37: x[d] = Math.imul(a, b); break;
        case 38: x[d] = mulhu(a, b) - (a < 0 ? b : 0) - (b < 0 ? a : 0); break;
        case 39: x[d] = mulhu(a, b) - (a < 0 ? b : 0); break;
        case 40: x[d] = mulhu(a, b); break;
        case 41: x[d] = b === 0 ? -1 : a / b; break;
        case 42: x[d] = b === 0 ? -1 : (a >>> 0) / (b >>> 0); break;
        case 43: x[d] = b === 0 ? a : a % b; break;
        case 44: x[d] = b === 0 ? a : (a >>> 0) % (b >>> 0); break;
        case 45: break;
        default: this.fail('illegal instruction', i * 4); break loop;
      }
      i++;
    }
    this.pc = i * 4; this.count += budget - left;
    return done;
  }
}
