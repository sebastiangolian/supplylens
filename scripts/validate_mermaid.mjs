#!/usr/bin/env node
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import mermaid from "mermaid";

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
mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });

let count = 0;
for (const file of markdownFiles) {
  const content = readFileSync(file, "utf8");
  const blocks = [...content.matchAll(/^```mermaid\s*\n([\s\S]*?)^\`\`\`\s*$/gm)];
  for (let index = 0; index < blocks.length; index += 1) {
    const source = blocks[index][1].trim();
    try {
      await mermaid.parse(source);
      count += 1;
    } catch (error) {
      console.error(`Invalid Mermaid diagram in ${file} (block ${index + 1}):`);
      console.error(error instanceof Error ? error.message : String(error));
      process.exitCode = 1;
    }
  }
}

if (process.exitCode) process.exit(process.exitCode);
console.log(`Mermaid syntax validation passed: ${count} diagrams across ${markdownFiles.length} documentation files.`);
