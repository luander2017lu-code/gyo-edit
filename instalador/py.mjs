// Roda um script Python do projeto com o Python que existir (python no Windows, python3 no Mac).
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { python } from './lib.mjs';
const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const py = python();
if (!py) { console.error('Python não encontrado: rode node instalador/gyo.mjs atualizar'); process.exit(1); }
const [script, ...resto] = process.argv.slice(2);
const r = spawnSync(py[0], [...py.slice(1), path.resolve(raiz, script), ...resto], { stdio: 'inherit', env: { ...process.env, PYTHONUTF8: '1' } });
process.exit(r.status ?? 1);
