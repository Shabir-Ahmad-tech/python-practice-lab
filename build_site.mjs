import { mkdir, readFile, writeFile } from 'node:fs/promises';

const assets = {};
const files = {
  '/': ['index.html', 'text/html'], '/style.css': ['style.css', 'text/css'],
  '/app.js': ['app.js', 'application/javascript'],
  '/learning.css': ['learning.css', 'text/css'], '/course.css': ['course.css', 'text/css'],
  '/course.js': ['course.js', 'application/javascript'], '/stepper.js': ['stepper.js', 'application/javascript'],
  '/errors.js': ['errors.js', 'application/javascript'], '/analytics.js': ['analytics.js', 'application/javascript'],
  '/runner.html': ['runner.html', 'text/html'], '/runner.js': ['runner.js', 'application/javascript'],
  '/python-worker.js': ['python-worker.js', 'application/javascript'],
};
for (const [path, [file, type]] of Object.entries(files)) {
  assets[path] = { type, body: await readFile(new URL(`./web/${file}`, import.meta.url), 'utf8') };
}
const output = new URL('./dist/server/', import.meta.url);
const workerSource = await readFile(new URL('./site_worker.mjs', import.meta.url), 'utf8');
const worker = workerSource.replace(/^export (?=(?:async )?function )/gm, '');
const catalog = JSON.parse(await readFile(new URL('./curriculum/catalog.json', import.meta.url), 'utf8'));
const lessons = JSON.parse(await readFile(new URL('./curriculum/lessons.json', import.meta.url), 'utf8'));
const quizzes = JSON.parse(await readFile(new URL('./curriculum/quizzes.json', import.meta.url), 'utf8'));
await mkdir(output, { recursive: true });
await writeFile(new URL('index.js', output), `const ASSETS = ${JSON.stringify(assets)};\n${worker}\nexport default createSiteWorker(${JSON.stringify(catalog)}, ASSETS, 'CF-Connecting-IP', ${JSON.stringify(lessons)}, ${JSON.stringify(quizzes)});\n`);
console.log(`Packaged ${Object.keys(assets).length} public assets and the learning API.`);
