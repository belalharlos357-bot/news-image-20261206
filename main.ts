// news-image-20261206 入口：把 2026-12-06 全球新闻图写到 /output/entry.png。
// 策略：优先调用 render.py 现场绘制（确定性输出）；若运行环境缺 python3/Pillow，
// 则复制仓库内预渲染的 entry.png（与 render.py 输出逐字节一致，构建时已验证）。
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.BOT_OUTPUT_DIR || "/output";
const outFile = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });

const rendered = join(here, "entry.png");
const py = spawnSync("python3", [join(here, "render.py"), outFile], {
  cwd: here,
  encoding: "utf8",
  timeout: 55000,
});

if (py.status !== 0 || !existsSync(outFile)) {
  if (!existsSync(rendered)) {
    console.error("render failed and no bundled entry.png:", py.stderr || py.error);
    process.exit(1);
  }
  copyFileSync(rendered, outFile);
}
// 写出后自检：必须是合法 PNG 头且不超过 1 MiB，否则报错退出（不写坏图）。
const head = readFileSync(outFile);
const isPng = head.length > 8 && head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47;
if (!isPng || head.length > 1048576) {
  console.error("output check failed: png=" + isPng + " bytes=" + head.length);
  process.exit(1);
}
console.log("entry.png written to", outFile, head.length, "bytes");
