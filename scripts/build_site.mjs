import { mkdir, readFile, writeFile } from 'node:fs/promises';

const assets = {};
const files = {
  '/': ['index.html', 'text/html'], '/style.css': ['style.css', 'text/css'],
  '/app.js': ['app.js', 'application/javascript'],
  '/icons.js': ['icons.js', 'application/javascript'],
  '/learning.css': ['learning.css', 'text/css'], '/lesson-reader.js': ['lesson-reader.js', 'application/javascript'],
  '/tracer.js': ['tracer.js', 'application/javascript'],
  '/quiz.js': ['quiz.js', 'application/javascript'],
  '/review.js': ['review.js', 'application/javascript'],
  '/project.js': ['project.js', 'application/javascript'],
  '/runner.html': ['runner.html', 'text/html'], '/runner.js': ['runner.js', 'application/javascript'],
  '/python-worker.js': ['python-worker.js', 'application/javascript'],
};
for (const [path, [file, type]] of Object.entries(files)) {
  assets[path] = { type, body: await readFile(new URL(`../web/${file}`, import.meta.url), 'utf8') };
}
const output = new URL('../dist/server/', import.meta.url);
const workerSource = await readFile(new URL('../backend/site_worker.mjs', import.meta.url), 'utf8');
const worker = workerSource.replace(/^export function createSiteWorker\(/m, 'function createSiteWorker(');
const catalog = JSON.parse(await readFile(new URL('../curriculum/catalog.json', import.meta.url), 'utf8'));
const lessons = JSON.parse(await readFile(new URL('../curriculum/lessons.json', import.meta.url), 'utf8'));
const quizParts = await Promise.all([1, 2, 3].map(async part =>
  JSON.parse(await readFile(new URL(`../curriculum/quizzes-${part}.json`, import.meta.url), 'utf8'))));
const quizzes = Object.assign({}, ...quizParts);
const reviewMap = JSON.parse(await readFile(new URL('../curriculum/review-map.json', import.meta.url), 'utf8'));
await mkdir(output, { recursive: true });
await writeFile(new URL('index.js', output), `const ASSETS = ${JSON.stringify(assets)};\n${worker}\nexport default createSiteWorker(${JSON.stringify(catalog)}, ASSETS, 'CF-Connecting-IP', ${JSON.stringify(lessons)}, ${JSON.stringify(quizzes)}, ${JSON.stringify(reviewMap)});\n`);
console.log(`Packaged ${Object.keys(assets).length} public assets and the learning API.`);
