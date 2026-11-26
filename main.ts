// World in One Day — make.fun news-image-20261125 entry.
//
// The image is rendered offline (see tools/build-image.py) and shipped in
// this repository as entry.png. This program's only job is to place that
// exact file at the grader's output path and verify it is a whole PNG, so
// two runs always write the same bytes.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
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
// The competition caps the image at 1024x1024 px and 1 MiB: read the
// declared size straight from the PNG IHDR chunk and refuse anything
// outside the contract instead of silently shipping it.
if (bytes.length < 24 || bytes.subarray(12, 16).toString("latin1") !== "IHDR") {
  throw new Error("entry.png has no IHDR chunk");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}
if (bytes.length > 1024 * 1024) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}
const sha256 = createHash("sha256").update(bytes).digest("hex");
console.log(`wrote ${dst} (${statSync(dst).size} bytes, ${width}x${height}, sha256 ${sha256})`);
