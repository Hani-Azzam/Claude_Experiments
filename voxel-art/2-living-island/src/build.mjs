// Bundles three.js and the source into ../index.html. No external requests in the result.
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), out = process.argv[2] || path.join(here, '../index.html');
const opt = { bundle: true, minify: true, format: 'iife', target: 'es2021', write: false, legalComments: 'none' };
const wk = await build({ entryPoints: [path.join(here, 'worker.js')], ...opt });
const r = await build({ entryPoints: [path.join(here, 'main.js')], ...opt, define: { WORKER_SOURCE: JSON.stringify(wk.outputFiles[0].text) } });
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const pj = path.join(here, 'poster-inline.jpg'); const poster = fs.existsSync(pj) ? 'data:image/jpeg;base64,' + fs.readFileSync(pj).toString('base64') : 'data:image/gif;base64,R0lGODlhAQABAAAAACw=';
const html = fs.readFileSync(path.join(here, 'template.html'), 'utf8').replace('__POSTER__', () => poster).replace('__SCRIPT__', () => '/* three.js r170, MIT License, Copyright 2010-2024 Three.js Authors */' + js);
fs.writeFileSync(out, html); console.log(out, (html.length / 1024).toFixed(0) + ' KB');
