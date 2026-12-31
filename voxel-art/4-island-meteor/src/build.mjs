// Bundles the film into one page, ../film.html. Open it to preview: space plays, the arrow keys step.
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), out = process.argv[2] || path.join(here, '../film.html');
const r = await build({ entryPoints: [path.join(here, 'page.js')], bundle: true, minify: !process.env.DEV, format: 'iife', target: 'es2022', write: false, legalComments: 'none', loader: { '.json': 'json' } });
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
fs.writeFileSync(out, fs.readFileSync(path.join(here, 'template.html'), 'utf8').replace('__SCRIPT__', () => '/* three.js r170, MIT License, Copyright 2010-2024 Three.js Authors */' + js)); console.log(out, (js.length / 1024).toFixed(0) + ' KB');
