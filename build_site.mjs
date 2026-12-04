import { mkdir, readFile, writeFile } from 'node:fs/promises';

const assets = {};
const files = {
  '/': ['index.html', 'text/html'], '/style.css': ['style.css', 'text/css'],
  '/app.js': ['app.js', 'application/javascript'], '/course.json': ['course.json', 'application/json'],
  '/guided.js': ['guided.js', 'application/javascript'],
  '/learning.css': ['learning.css', 'text/css'], '/lesson-reader.js': ['lesson-reader.js', 'application/javascript'],
  '/lesson-content-1.js': ['lesson-content-1.js', 'application/javascript'],
  '/lesson-content-2.js': ['lesson-content-2.js', 'application/javascript'],
  '/topic-drills.js': ['topic-drills.js', 'application/javascript'],
  '/sheets.js': ['sheets.js', 'application/javascript'], '/sheets.css': ['sheets.css', 'text/css'],
  '/sheet-data.js': ['sheet-data.js', 'application/javascript'], '/sheet-demos.js': ['sheet-demos.js', 'application/javascript'],
  '/runner.html': ['runner.html', 'text/html'], '/runner.js': ['runner.js', 'application/javascript'],
  '/python-worker.js': ['python-worker.js', 'application/javascript'],
};
for (const [path, [file, type]] of Object.entries(files)) {
  assets[path] = { type, body: await readFile(new URL(`./web/${file}`, import.meta.url), 'utf8') };
}
const output = new URL('./dist/server/', import.meta.url);
const workerSource = await readFile(new URL('./site_worker.mjs', import.meta.url), 'utf8');
const worker = workerSource.replace(/^export function createSiteWorker\(/m, 'function createSiteWorker(');
await mkdir(output, { recursive: true });
await writeFile(new URL('index.js', output), `const ASSETS = ${JSON.stringify(assets)};\n${worker}\nexport default createSiteWorker(JSON.parse(ASSETS['/course.json'].body), ASSETS);\n`);
console.log(`Packaged ${Object.keys(assets).length} public assets and the classroom API.`);
