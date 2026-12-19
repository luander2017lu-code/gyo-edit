// Abre o earshot (análise de áudio) de onde o uv instalou, em qualquer sistema.
import { spawn } from 'node:child_process';
import path from 'node:path';
import { CASA, WIN } from './lib.mjs';
const p = spawn(path.join(CASA, '.local', 'bin', WIN ? 'earshot.exe' : 'earshot'), ['mcp'], { stdio: 'inherit', env: { ...process.env, EARSHOT_THREADS: process.env.EARSHOT_THREADS || '3' } });
p.on('error', e => { console.error('earshot não abriu: ' + e.message); process.exit(1); });
p.on('exit', c => process.exit(c ?? 1));
