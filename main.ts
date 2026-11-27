// News-image 20261126 v2 — "THE WORLD IN ONE DAY", Friday 27 November 2026.
// The entry is the rendered broadsheet in entry.png (drawn fresh for this
// round by draw.py in this repository). This program's only job is to hand
// that image to the grader exactly as it is, at /output/entry.png.
// It never reads the network, never writes outside the output directory,
// and never mutates the image — the graded file is byte-identical to the
// one the renderer produced.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const here = new URL(".", import.meta.url).pathname;

mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log("entry.png copied to", outDir);
