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
  let destino = path.join(BACKUP, path.basename(p));
  for (let i = 2; existe(destino); i++) destino = path.join(BACKUP, `${path.basename(p)}-${i}`);   // dois itens com o mesmo nome não se sobrescrevem
  fs.renameSync(p, destino);
  console.log(`   já existia: guardei em ${destino}`);
}

/** Baixa um repositório público para uma pasta ao lado e só então o coloca no lugar: download interrompido não deixa cópia quebrada. */
function clonar(url, destino) {
  const tmp = destino + '.parcial';
  fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 3 });
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  rodar('git', ['clone', '--quiet', '--no-checkout', url, tmp]);
  fs.renameSync(tmp, destino);
}

/** Deixa o repositório público na versão exata de fontes.json. Cópia quebrada (por exemplo, de um download interrompido) é guardada e baixada de novo. */
export function repositorio(f, destino) {
  const git = (...a) => rodar('git', ['-C', destino, ...a], { tolerar: true });
  const versao = () => git('-c', 'advice.detachedHead=false', '-c', 'core.longpaths=true', 'checkout', '--quiet', '--force', f.versao).ok;
  if (existe(path.join(destino, '.git'))) {
    if (git('rev-parse', 'HEAD').saida === f.versao && existe(path.join(destino, '.git', 'index')) && git('cat-file', '-e', f.versao + '^{tree}').ok) return;
    if (!git('cat-file', '-e', f.versao).ok) git('fetch', '--quiet', 'origin');
    if (versao()) return;
    guardar(destino);                                              // não deu: a cópia está quebrada
  } else if (existe(destino)) guardar(destino);
  clonar(f.repo, destino);
  if (!versao()) {
    git('fetch', '--quiet', 'origin');
    if (!versao()) throw new Error('a versão ' + f.versao.slice(0, 7) + ' não existe mais em ' + f.repo);
  }
}

/** Three.js na versão exata, em ~/ferramentas-video/kit-web. Os outros pacotes que já estiverem lá continuam. */
export function instalarThree(versao) {
  const kit = path.join(FV, 'kit-web'), atual = () => lerJson(path.join(kit, 'node_modules', 'three', 'package.json')).version;
  if (atual() === versao) return `ok (${versao})`;
  fs.mkdirSync(kit, { recursive: true });
  if (!existe(path.join(kit, 'package.json'))) gravarJson(path.join(kit, 'package.json'), { name: 'kit-web', private: true });   // sem ele, o npm instalaria na pasta de cima
  rodar('npm', ['install', `three@${versao}`, '--save-exact', '--no-audit', '--no-fund'], { cwd: kit });
  if (atual() !== versao) throw new Error('o Three.js não apareceu em ' + kit);
  return `${versao} instalado agora`;
}

/** Abre a pasta no Finder (Mac) ou no Explorer (Windows). Se não der, segue sem avisar. */
export function abrirPasta(p) {
  try { rodar(WIN ? 'explorer' : MAC ? 'open' : 'xdg-open', [p], { tolerar: true, timeout: 10000 }); } catch { /* sem janela gráfica */ }
}

/** Liga as skills próprias do repositório em ~/.claude/skills. */
export function ligarSkills(raiz) {
  let n = 0;
  for (const s of fs.readdirSync(path.join(raiz, 'skills'))) {
    if (existe(path.join(raiz, 'skills', s, 'SKILL.md')) && ligar(path.join(raiz, 'skills', s), path.join(SKILLS, s))) n++;
  }
  return n;
}
