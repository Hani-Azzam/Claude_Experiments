// Writes ../events.json from the built film.
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), { b, p } = await createRequire(import.meta.url)('./browser.cjs')(); const e = await p.evaluate(() => window.filmEvents()); await b.close();
const one = (v) => JSON.stringify(v).replace(/,"/g, ', "').replace(/":/g, '": '), txt = '{\n' + Object.entries(e).map(([k, v]) => `  "${k}": ` + (Array.isArray(v) ? '[\n' + v.map((o) => '    ' + one(o)).join(',\n') + '\n  ]' : one(v))).join(',\n') + '\n}\n'; JSON.parse(txt); fs.writeFileSync(path.join(here, '../events.json'), txt); console.log(txt);
