// Funções comuns do instalador. Só Node, sem dependências.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export const WIN = process.platform === 'win32';
export const MAC = process.platform === 'darwin';
export const CASA = os.homedir();
export const FV = path.join(CASA, 'ferramentas-video');
export const SKILLS = path.join(CASA, '.claude', 'skills');
export const ESTADO = path.join(CASA, '.gyo-edit.json');
const BACKUP = path.join(CASA, '.gyo-edit-backup', new Date().toISOString().replace(/[:.]/g, '-'));

// uv e earshot moram em ~/.local/bin, que pode não estar no PATH desta janela
process.env.PATH = [process.env.PATH, path.join(CASA, '.local', 'bin'), ...(MAC ? ['/opt/homebrew/bin', '/usr/local/bin'] : [])].join(path.delimiter);

export const existe = p => fs.existsSync(p);
export const lerJson = (p, d = {}) => { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch { return d; } };
export const gravarJson = (p, v) => fs.writeFileSync(p, JSON.stringify(v, null, 2) + '\n');

/** Roda um programa. Lança erro se falhar (a não ser com {tolerar:true}). */
export function rodar(cmd, args = [], o = {}) {
  // no Windows, npm e npx são .cmd e precisam do cmd.exe
  const cmdWin = WIN && /^(npm|npx|hyperframes)$/.test(cmd);
  const aspas = a => (/[\s&()^<>]/.test(a) ? `"${a}"` : a);
  const r = spawnSync(cmdWin ? [cmd, ...args].map(aspas).join(' ') : cmd, cmdWin ? [] : args, {
    cwd: o.cwd, shell: cmdWin, encoding: 'utf8', timeout: o.timeout, windowsHide: true, maxBuffer: 1 << 28,
    stdio: o.mostrar ? 'inherit' : ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, PYTHONUTF8: '1', GIT_LFS_SKIP_SMUDGE: '1', ...o.env },
  });
  const saida = (r.stdout || '').trim(), erro = (r.stderr || '').trim();
  const ok = !r.error && r.status === 0;
  if (!ok && !o.tolerar) throw new Error(`${cmd} ${args.slice(0, 3).join(' ')}: ${r.error?.message || erro.split('\n').slice(-4).join(' | ') || 'código ' + r.status}`);
  return { ok, saida, erro };
}

/** Python 3.9+ do sistema: [comando, ...argumentos] ou null. */
export function python() {
  for (const c of WIN ? [['python'], ['py', '-3'], ['python3']] : [['python3'], ['python3.12'], ['python']]) {
    const r = rodar(c[0], [...c.slice(1), '-c', 'import sys;print(sys.version_info>=(3,9))'], { tolerar: true });
    if (r.ok && r.saida === 'True') return c;
  }
  return null;
}

/** Cria um atalho de pasta (junção no Windows, link no Mac). Pasta que já existia vai para o backup, nunca é apagada. */
export function ligar(alvo, atalho) {
  const st = fs.lstatSync(atalho, { throwIfNoEntry: false });
  if (st?.isSymbolicLink()) {
    let real = null;
    try { real = fs.realpathSync(atalho); } catch { /* atalho quebrado */ }
    if (real === fs.realpathSync(alvo)) return false;
    fs.unlinkSync(atalho);
  } else if (st) guardar(atalho);
  fs.mkdirSync(path.dirname(atalho), { recursive: true });
  fs.symlinkSync(alvo, atalho, WIN ? 'junction' : 'dir');
  return true;
}

export function guardar(p) {
  fs.mkdirSync(BACKUP, { recursive: true });
  const destino = path.join(BACKUP, path.basename(p));
  fs.renameSync(p, destino);
  console.log(`   já existia: guardei em ${destino}`);
}

/** Liga as skills próprias do repositório em ~/.claude/skills. */
export function ligarSkills(raiz) {
  let n = 0;
  for (const s of fs.readdirSync(path.join(raiz, 'skills'))) {
    if (existe(path.join(raiz, 'skills', s, 'SKILL.md')) && ligar(path.join(raiz, 'skills', s), path.join(SKILLS, s))) n++;
  }
  return n;
}
