import { readFile } from "node:fs/promises";
import sharp from "sharp";

// Keep the same vector outline in the navigation bar and the raster metadata.
const mark = await readFile("src/icons/cat.svg", "utf8");
const tile = `<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 72 72">
  <rect width="72" height="72" rx="17" fill="#fbe6f0"/>
  <g transform="translate(4 4)" color="#392630">${mark}</g>
</svg>`;
await sharp(Buffer.from(tile)).png().toFile("public/favicon/cat.png");
