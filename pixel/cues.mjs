// Shot list of an episode in bars, for writing its sound: node pixel/cues.mjs nye [with RETIME=...]
const { shots, DUR } = await import(`./${process.argv[2]}.mjs`).then((m) => ({ shots: m.CUES, DUR: m.DUR }));
console.log(process.argv[2], DUR.toFixed(2), Object.entries(shots).map(([k, v]) => `${k} ${v}`).join(', '));
