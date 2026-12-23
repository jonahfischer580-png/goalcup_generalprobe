// Quantize + meshopt-compress the raw GLBs written by cad/build.py
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import { existsSync, statSync } from 'node:fs';
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
for (const n of ['hall', 'station2']) {
  const src = `.cache/${n}.glb`, dst = `public/models/${n}.glb`;
  if (!existsSync(src)) continue;
  const doc = await io.read(src);
  await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 13, quantizeNormal: 8, quantizeTexcoord: 16 }));
  await io.write(dst, doc);
  console.log(n, doc.getRoot().listNodes().length, 'nodes', (statSync(src).size / 1024).toFixed(0), 'KB ->', (statSync(dst).size / 1024).toFixed(0), 'KB');
}
