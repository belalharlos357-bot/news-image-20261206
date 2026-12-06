// news-image-20261206 v2 入口：优先用 python3 + PIL 现场渲染（确定性），
// 无 python3/PIL 时回退复制预渲染的 entry.png。沙盒约束：只读副本、cwd=/、
// 无 ffmpeg、输出目录可写（/output 或 OUTPUT_DIR）。纯 JS/TS，无原生插件。
// 事实口径见 NOTE.md；画面由 render.py 生成，本文件只负责调度与落盘。

type Runtime = "deno" | "bun" | "node";

function detectRuntime(): Runtime {
  const g = globalThis as Record<string, unknown>;
  if (typeof g.Deno !== "undefined") return "deno";
  if (typeof g.Bun !== "undefined") return "bun";
  return "node";
}

const RT = detectRuntime();

// 脚本所在目录（不依赖 cwd，沙盒 cwd=/ 也能定位资源）
function scriptDir(): string {
  const url = new URL(import.meta.url);
  let p = decodeURIComponent(url.pathname);
  if (/^\/[A-Za-z]:/.test(p)) p = p.slice(1); // Windows 路径兼容
  const i = p.lastIndexOf("/");
  return i > 0 ? p.slice(0, i) : ".";
}

function joinPath(...parts: string[]): string {
  return parts
    .map((p, i) => (i === 0 ? p.replace(/\/+$/, "") : p.replace(/^\/+|\/+$/g, "")))
    .filter((p) => p.length > 0)
    .join("/");
}

async function exists(path: string): Promise<boolean> {
  try {
    if (RT === "deno") {
      await (globalThis as any).Deno.stat(path);
      return true;
    }
    if (RT === "bun") return await (globalThis as any).Bun.file(path).exists();
    const fs = await import("node:fs");
    return fs.existsSync(path);
  } catch {
    return false;
  }
}

async function readBytes(path: string): Promise<Uint8Array> {
  if (RT === "deno") return await (globalThis as any).Deno.readFile(path);
  if (RT === "bun") return new Uint8Array(await (globalThis as any).Bun.file(path).arrayBuffer());
  const fs = await import("node:fs");
  return new Uint8Array(fs.readFileSync(path));
}

async function writeBytes(path: string, data: Uint8Array): Promise<void> {
  if (RT === "deno") {
    await (globalThis as any).Deno.writeFile(path, data);
    return;
  }
  if (RT === "bun") {
    await (globalThis as any).Bun.write(path, data);
    return;
  }
  const fs = await import("node:fs");
  fs.writeFileSync(path, data);
}

async function ensureDir(path: string): Promise<boolean> {
  try {
    if (RT === "deno") await (globalThis as any).Deno.mkdir(path, { recursive: true });
    else if (RT === "bun") {
      const fs = await import("node:fs");
      fs.mkdirSync(path, { recursive: true });
    } else {
      const fs = await import("node:fs");
      fs.mkdirSync(path, { recursive: true });
    }
    return true;
  } catch {
    return false;
  }
}

// 输出目录候选：OUTPUT_DIR > /output > 脚本目录；取第一个可写的
async function pickOutputDir(dir: string): Promise<string> {
  const g = globalThis as any;
  const envOut =
    RT === "deno" ? g.Deno.env.get("OUTPUT_DIR") : (g.process?.env?.OUTPUT_DIR as string | undefined);
  const candidates = [envOut, "/output", dir].filter(
    (c): c is string => typeof c === "string" && c.length > 0,
  );
  for (const c of candidates) {
    if (await ensureDir(c)) {
      const probe = joinPath(c, ".write-probe");
      try {
        await writeBytes(probe, new Uint8Array([1]));
        if (RT === "deno") await g.Deno.remove(probe).catch(() => {});
        else {
          const fs = await import("node:fs");
          fs.rmSync(probe, { force: true });
        }
        return c;
      } catch {
        continue;
      }
    }
  }
  return dir;
}

// 运行外部命令并返回退出码；命令不存在时返回 -1（走回退路径，不抛错中断）
async function runCommand(cmd: string, args: string[], cwd: string): Promise<number> {
  try {
    if (RT === "deno") {
      const Deno = (globalThis as any).Deno;
      const proc = new Deno.Command(cmd, {
        args,
        cwd,
        stdout: "piped",
        stderr: "piped",
      });
      const out = await proc.output();
      return out.code;
    }
    if (RT === "bun") {
      const Bun = (globalThis as any).Bun;
      const proc = Bun.spawnSync([cmd, ...args], { cwd, stdout: "pipe", stderr: "pipe" });
      return proc.exitCode ?? -1;
    }
    const cp = await import("node:child_process");
    const res = cp.spawnSync(cmd, args, { cwd, encoding: "utf8" });
    return typeof res.status === "number" ? res.status : -1;
  } catch {
    return -1;
  }
}

async function fileSize(path: string): Promise<number> {
  try {
    const data = await readBytes(path);
    return data.length;
  } catch {
    return 0;
  }
}

async function main(): Promise<void> {
  const dir = scriptDir();
  const renderPy = joinPath(dir, "render.py");
  const prerendered = joinPath(dir, "entry.png");
  const outDir = await pickOutputDir(dir);
  const outPng = joinPath(outDir, "entry.png");

  let rendered = false;
  if (await exists(renderPy)) {
    // 依次尝试 python3 / python；render.py 自带确定性（固定调色板量化），
    // 多次运行字节一致，沙盒与本地同哈希。
    for (const py of ["python3", "python"]) {
      const code = await runCommand(py, [renderPy, outPng], dir);
      if (code === 0 && (await fileSize(outPng)) > 10000) {
        rendered = true;
        console.log(`rendered via ${py}: ${outPng}`);
        break;
      }
    }
  }

  if (!rendered) {
    // 回退：复制预渲染成品（与 render.py 同源生成，哈希一致性由构建期验证保证）
    if (!(await exists(prerendered))) {
      console.error("render.py unavailable and no pre-rendered entry.png found");
      const g = globalThis as any;
      if (RT === "deno") g.Deno.exit(1);
      else g.process.exit(1);
    }
    if (prerendered !== outPng) {
      await writeBytes(outPng, await readBytes(prerendered));
    }
    console.log(`fallback copy: ${outPng}`);
  }

  const size = await fileSize(outPng);
  console.log(`entry.png ready: ${size} bytes at ${outPng}`);
}

await main();
