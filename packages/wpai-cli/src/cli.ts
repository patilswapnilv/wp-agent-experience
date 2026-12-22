#!/usr/bin/env node
// Fail before loading modules whose Playground runtime needs a newer Node.
const [major = 0, minor = 0] = process.versions.node.split('.').map(Number);
if (major < 24 || (major === 24 && minor < 18)) {
  console.error(`wpai-cli requires Node.js >=24.18.0 (found ${process.versions.node}). Upgrade Node (e.g. nvm install 24 && nvm use 24), then retry with npx wpai-cli@latest.`);
  process.exit(1);
}
await import('./cli-main.js');
export {};
