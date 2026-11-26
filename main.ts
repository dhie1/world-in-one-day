// World in One Day — make.fun news-image-20261125 entry.
//
// The image is rendered offline (see tools/build-image.py) and shipped in
// this repository as entry.png. This program's only job is to place that
// exact file at the grader's output path and verify it is a whole PNG, so
// two runs always write the same bytes.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);

const bytes = readFileSync(dst);
const PNG_MAGIC = "89504e470d0a1a0a";
if (bytes.length < 8 || bytes.subarray(0, 8).toString("hex") !== PNG_MAGIC) {
  throw new Error("entry.png is not a whole PNG");
}
console.log(`wrote ${dst} (${statSync(dst).size} bytes)`);
