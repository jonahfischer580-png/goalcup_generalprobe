// Handle on the emulated processor (game/cpu.c, a RISC-V RV32IM interpreter compiled to WebAssembly).
export const RAM = 512 * 1024, IO = 0x10000000;
const WHY = ['', 'illegal instruction', 'bad read', 'bad write', 'bad jump'];

export const compile = (bytes) => WebAssembly.compile(bytes);

export class CPU {
  constructor(module, image) {
    const e = this.e = new WebAssembly.Instance(module).exports, at = e.ram_at(), mem = e.memory.buffer;
    this.u8 = new Uint8Array(mem, at, RAM); this.i32 = new Int32Array(mem, at, RAM / 4); this.x = new Int32Array(mem, e.regs_at(), 33);
    this.u8.set(image); e.load(); this.count = 0; this.frames = 0; this.keys = 0; this.time = 0;
  }
  get pc() { return this.e.get_pc() >>> 0; }
  set pc(v) { this.e.jump(v); }
  get trap() { const t = this.e.get_trap(); return t ? `${WHY[t]} at 0x${this.pc.toString(16)}` : null; }
  // runs until the program says "picture finished" (true) or the budget is used up (false)
  run(budget) { this.e.set(this.keys, this.time); const n = this.e.run(budget); this.count += Math.abs(n); if (n < 0) this.frames++; return n < 0; }
}
