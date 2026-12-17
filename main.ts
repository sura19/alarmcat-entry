// World's Worst Alarm Clock: Wake the Cat
//
// The artwork (entry.png) was drawn at build time by draw.py with
// Pillow. At grading time this program only copies that finished
// image into the output directory, using nothing but the Node.js
// standard library so it runs in the plain grader image.

import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
if (!existsSync(source)) {
  throw new Error(`entry.png not found next to main.ts (looked in ${here})`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(outDir, { recursive: true });

const dest = join(outDir, "entry.png");
copyFileSync(source, dest);

// Sanity check: the copy must be byte-for-byte the same size.
if (statSync(dest).size !== statSync(source).size) {
  throw new Error("copied entry.png has a different size than the source");
}
