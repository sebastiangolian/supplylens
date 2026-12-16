#!/usr/bin/env node
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { JSDOM } from "jsdom";

const root = process.cwd();
const docsRoot = join(root, "docs");
const markdownFiles = [];

function walk(directory) {
  for (const entry of readdirSync(directory)) {
    const path = join(directory, entry);
    if (statSync(path).isDirectory()) walk(path);
    else if (path.endsWith(".md")) markdownFiles.push(path);
  }
}

walk(docsRoot);

// Mermaid's v12 parser imports DOMPurify even for syntax-only parsing.
// Provide a real DOM before importing Mermaid so DOMPurify initializes as
// an instance (with addHook/sanitize), rather than its unbound Node factory.
const { window } = new JSDOM("");
globalThis.window = window;
globalThis.document = window.document;
const { default: DOMPurify } = await import("dompurify");
globalThis.DOMPurify = DOMPurify;

if (typeof DOMPurify.addHook !== "function" || typeof DOMPurify.sanitize !== "function") {
  throw new TypeError(
    `DOMPurify initialization failed: addHook=${typeof DOMPurify.addHook}, sanitize=${typeof DOMPurify.sanitize}`,
  );
}

const { default: mermaid } = await import("mermaid");
mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });

let count = 0;
let failures = 0;
for (const file of markdownFiles) {
  const content = readFileSync(file, "utf8");
  const blocks = [...content.matchAll(/^\`\`\`mermaid\\s*\\n([\\s\\S]*?)^\`\`\`\\s*$/gm)];
  for (let index = 0; index < blocks.length; index += 1) {
    const source = blocks[index][1].trim();
    try {
      await mermaid.parse(source);
      count += 1;
    } catch (error) {
      failures += 1;
      const message = error instanceof Error ? error.message : String(error);
      console.error(
        `Invalid Mermaid diagram: file=${file}, block=${index + 1}, ` +
        `firstLine=${JSON.stringify(source.split("\\n")[0])}, ` +
        `sourceLength=${source.length}, error=${message}`,
      );
    }
  }
}

if (failures > 0) {
  console.error(`Mermaid validation failed: ${failures} of ${count + failures} diagrams rejected.`);
  process.exit(1);
}

console.log(
  `Mermaid syntax validation passed: ${count} diagrams across ${markdownFiles.length} documentation files.`,
);
