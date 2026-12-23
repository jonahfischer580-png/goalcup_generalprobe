// Checks every instruction of game/cpu.c against exact big-integer arithmetic, on edge values and random numbers.
import { CPU, IO, compile } from '../src/cpu.js';
import { readFileSync } from 'node:fs';
const chip = await compile(readFileSync('public/game/cpu.wasm'));
const U = (v) => BigInt.asUintN(32, BigInt(v)), S = (v) => BigInt.asIntN(32, BigInt(v)), W = (v) => Number(BigInt.asIntN(32, v));
const MIN = -(2n ** 31n);
const R = { add: [0, 0, (a, b) => S(a) + S(b)], sub: [0, 32, (a, b) => S(a) - S(b)], sll: [1, 0, (a, b) => U(a) << (U(b) & 31n)], slt: [2, 0, (a, b) => S(a) < S(b) ? 1n : 0n], sltu: [3, 0, (a, b) => U(a) < U(b) ? 1n : 0n],
  xor: [4, 0, (a, b) => U(a) ^ U(b)], srl: [5, 0, (a, b) => U(a) >> (U(b) & 31n)], sra: [5, 32, (a, b) => S(a) >> (U(b) & 31n)], or: [6, 0, (a, b) => U(a) | U(b)], and: [7, 0, (a, b) => U(a) & U(b)],
  mul: [0, 1, (a, b) => S(a) * S(b)], mulh: [1, 1, (a, b) => (S(a) * S(b)) >> 32n], mulhsu: [2, 1, (a, b) => (S(a) * U(b)) >> 32n], mulhu: [3, 1, (a, b) => (U(a) * U(b)) >> 32n],
  div: [4, 1, (a, b) => S(b) === 0n ? -1n : S(a) === MIN && S(b) === -1n ? MIN : S(a) / S(b)], divu: [5, 1, (a, b) => U(b) === 0n ? -1n : U(a) / U(b)],
  rem: [6, 1, (a, b) => S(b) === 0n ? S(a) : S(a) === MIN && S(b) === -1n ? 0n : S(a) % S(b)], remu: [7, 1, (a, b) => U(b) === 0n ? U(a) : U(a) % U(b)] };
const I = { addi: [0, R.add[2]], slti: [2, R.slt[2]], sltiu: [3, R.sltu[2]], xori: [4, R.xor[2]], ori: [6, R.or[2]], andi: [7, R.and[2]] };
const B = { beq: [0, (a, b) => S(a) === S(b)], bne: [1, (a, b) => S(a) !== S(b)], blt: [4, (a, b) => S(a) < S(b)], bge: [5, (a, b) => S(a) >= S(b)], bltu: [6, (a, b) => U(a) < U(b)], bgeu: [7, (a, b) => U(a) >= U(b)] };
const edge = [0, 1, -1, 2, 31, 32, 0x7fffffff, -0x80000000, 0xffff, 0x10000, -0x10000, 0x55555555, -0x55555556];
const rnd = () => Math.random() * 2 ** 32 | 0, pairs = edge.flatMap((a) => edge.map((b) => [a, b])).concat(Array.from({ length: 3000 }, () => [rnd(), rnd() >> (rnd() & 31)]));
let n = 0, bad = 0; const seen = new Set();
const same = (name, got, want, info) => { n++; seen.add(name); if (got !== want) { if (bad++ < 10) console.log('FAIL', name, info, 'got', got, 'want', want); } };
// a program is a list of words; words 0..3 are the header (jump over it, magic, end of code)
const prog = (...w) => { const code = [0x0100006f, 0, (4 + w.length) * 4, 0, ...w]; return new CPU(chip, new Uint8Array(new Int32Array(code).buffer)); };
const exec = (c, steps, a, b) => { c.x[1] = a; c.x[2] = b; c.pc = 16; c.run(steps); return c; };
for (const [k, [f3, f7, f]] of Object.entries(R)) { const c = prog(f7 << 25 | 2 << 20 | 1 << 15 | f3 << 12 | 3 << 7 | 0x33); for (const [a, b] of pairs) same(k, exec(c, 1, a, b).x[3], W(f(a, b)), [a, b]); }
for (const [k, [f3, f]] of Object.entries(I)) for (const m of [0, 1, -1, 2047, -2048, 1365]) { const c = prog(m << 20 | 1 << 15 | f3 << 12 | 3 << 7 | 0x13); for (const [a] of pairs.slice(0, 900)) same(k, exec(c, 1, a, 0).x[3], W(f(a, m)), [a, m]); }
for (const [k, f3, f7, f] of [['slli', 1, 0, R.sll[2]], ['srli', 5, 0, R.srl[2]], ['srai', 5, 32, R.sra[2]]]) for (let s = 0; s < 32; s++) { const c = prog(f7 << 25 | s << 20 | 1 << 15 | f3 << 12 | 3 << 7 | 0x13); for (const [a] of pairs.slice(0, 300)) same(k, exec(c, 1, a, 0).x[3], W(f(a, s)), [a, s]); }
for (const [k, [f3, f]] of Object.entries(B)) for (const off of [8, 4094 & ~3, -16]) { const w = (off >> 12 & 1) << 31 | (off >> 5 & 63) << 25 | 2 << 20 | 1 << 15 | f3 << 12 | (off >> 1 & 15) << 8 | (off >> 11 & 1) << 7 | 0x63; const c = prog(w); for (const [a, b] of pairs.slice(0, 500)) same(k, exec(c, 1, a, b).pc, f(a, b) ? 16 + off : 20, [a, b, off]); }
for (const v of [0x12345000, 0x80000000 | 0, 0xfffff000 | 0]) { same('lui', exec(prog(v | 3 << 7 | 0x37), 1, 0, 0).x[3], v, [v]); same('auipc', exec(prog(v | 3 << 7 | 0x17), 1, 0, 0).x[3], v + 16 | 0, [v]); }
for (const off of [2048, -16, 1048572, 4]) { const w = (off >> 20 & 1) << 31 | (off >> 1 & 1023) << 21 | (off >> 11 & 1) << 20 | (off >> 12 & 255) << 12 | 3 << 7 | 0x6f, c = exec(prog(w), 1, 0, 0); same('jal', c.pc, 16 + off, [off]); same('jal', c.x[3], 20, [off]); }
{ const c = exec(prog(-4 << 20 | 1 << 15 | 1 << 7 | 0x67), 1, 260, 0); same('jalr', c.pc, 256, []); same('jalr', c.x[1], 20, []); }
for (const [k, f3, size, sign] of [['lb', 0, 1, 1], ['lh', 1, 2, 1], ['lw', 2, 4, 1], ['lbu', 4, 1, 0], ['lhu', 5, 2, 0]]) for (let i = 0; i < 400; i++) { const c = prog(-8 << 20 | 1 << 15 | f3 << 12 | 3 << 7 | 0x03), v = rnd(), o = (rnd() & 3) & ~(size - 1); new DataView(c.u8.buffer, c.u8.byteOffset).setInt32(1000, v, true); let w = U(v) >> BigInt(o * 8); w = sign ? BigInt.asIntN(size * 8, w) : BigInt.asUintN(size * 8, w); same(k, exec(c, 1, 1008 + o, 0).x[3], W(w), [v, o]); }
for (const [k, f3, size] of [['sb', 0, 1], ['sh', 1, 2], ['sw', 2, 4]]) for (let i = 0; i < 400; i++) { const c = prog(-1 << 25 | 2 << 20 | 1 << 15 | f3 << 12 | 24 << 7 | 0x23), v = rnd(), o = (rnd() & 3) & ~(size - 1), d = new DataView(c.u8.buffer, c.u8.byteOffset); d.setInt32(1000, 0x5a5a5a5a, true); const e = new DataView(new ArrayBuffer(4)); e.setInt32(0, 0x5a5a5a5a, true); size === 1 ? e.setInt8(o, v) : size === 2 ? e.setInt16(o, v, true) : e.setInt32(o, v, true); exec(c, 1, 1008 + o, v); same(k, d.getInt32(1000, true), e.getInt32(0, true), [v, o]); }
{ const c = prog(5 << 20 | 0x13, 0x33 | 3 << 7); exec(c, 2, 0, 0); same('x0', c.x[0], 0, []); }
{ const c = exec(prog(0xffffffff | 0), 1, 0, 0); same('illegal stops', !!c.trap, true, []); const e = exec(prog(2 << 20 | 1 << 15 | 2 << 12 | 0x23), 1, 0, 7); same('code is write-protected', !!e.trap, true, []); const f = prog(2 << 20 | 1 << 15 | 2 << 12 | 0x23); same('picture signal', (f.x[1] = IO + 8, f.pc = 16, f.run(9)), true, []); }
console.log(`${n - bad} of ${n} comparisons right, ${seen.size} kinds of instruction and rule`); process.exit(bad ? 1 : 0);
