// Scene coordinates are encoded from the four actual trajectories of ABA.
import fs from 'node:fs';
import {observe, VIEW_NAMES} from './source-model.mjs';
const proof = JSON.parse(fs.readFileSync(new URL('../belege/paarzeugen.json', import.meta.url)));
const table = proof.attached_example;
const points = [];
for (let start = 0; start < 4; start++) {
  let state = start;
  for (let step = 0; step < 4; step++) {
    points.push({id: start * 4 + step, x: step - 1.5, y: state - 1.5,
      z: (start - 1.5) / 2, brightness: 1});
    if (step < 3) state = table['ABA'[step]][state];
  }
  if (state !== 0) throw Error('Unexpected final state');
}
const packet = {contract: 'halveth-perspective-corridor/0.1.0', evidenceKind: 'SYNTHETIC_GENERATED',
  source: points, observations: Object.fromEntries(VIEW_NAMES.map(v => [v, observe({points},v)]))};
fs.writeFileSync(new URL('../belege/ansichten.json', import.meta.url), JSON.stringify(packet,null,2)+'\n');
