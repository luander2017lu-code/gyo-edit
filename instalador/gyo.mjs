#!/usr/bin/env node
// GYO EDIT: instala, atualiza e envia o ambiente de vídeo. Windows e Mac.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import readline from 'node:readline/promises';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';
import { WIN, MAC, CASA, FV, SKILLS, ESTADO, existe, lerJson, gravarJson, rodar, python, ligar, guardar, ligarSkills, repositorio, instalarThree, abrirPasta } from './lib.mjs';
import * as cofre from './cofre.mjs';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const REPO = process.env.GYO_REPO || 'https://github.com/luander2017lu-code/gyo-edit.git';
const [comando = '', ...args] = process.argv.slice(2);
const falhas = [];

const AJUDA = `GYO EDIT
  gyo-edit [pasta]        instala, ou atualiza se já estiver instalado (padrão: ${path.join(CASA, 'Documents', 'GYO EDIT')})
  gyo-edit atualizar      busca a versão nova e completa o que faltar
  gyo-edit enviar "texto" envia as suas melhorias para todos
  gyo-edit cofre          traz ou guarda os seus dados particulares (projeto privado na sua conta do GitHub)
  gyo-edit conferir       mostra o que está funcionando neste computador`;

async function etapa(nome, fn) {
  console.log(`\n• ${nome}`);
  try { console.log(`   ${(await fn()) || 'ok'}`); }
  catch (e) { falhas.push(`${nome}: ${e.message}`); console.log(`   FALHOU: ${e.message}`); }
}

// ---------- programas básicos ----------
function programas() {
  const tem = (c, a) => () => rodar(c, [a], { tolerar: true }).ok;
  const lista = [
    ['git', tem('git', '--version'), 'Git.Git', 'git'],
    ['python', () => !!python(), 'Python.Python.3.12', 'python@3.12'],
    ['ffmpeg', tem('ffmpeg', '-version'), 'Gyan.FFmpeg', 'ffmpeg'],
    ['uv', tem('uv', '--version'), 'astral-sh.uv', 'uv'],
  ];
  const faltam = lista.filter(x => !x[1]());
  if (!faltam.length) return;
  console.log('\nInstalando programas que faltam: ' + faltam.map(x => x[0]).join(', '));
  if (MAC && !tem('brew', '--version')()) { console.log('No Mac é preciso o Homebrew. Instale por https://brew.sh e rode este comando de novo.'); process.exit(1); }
  if (!WIN && !MAC) { console.log('Neste sistema, instale manualmente: ' + faltam.map(x => x[0]).join(', ')); process.exit(1); }
  for (const x of faltam) {
    if (WIN) rodar('winget', ['install', '--id', x[2], '-e', '--accept-source-agreements', '--accept-package-agreements'], { mostrar: true, tolerar: true });
    else rodar('brew', ['install', x[3]], { mostrar: true, tolerar: true });
  }
  const ainda = lista.filter(x => !x[1]());
  if (ainda.length) { console.log(`\nFeche este terminal, abra outro e rode o mesmo comando para continuar.\n(Ainda não encontrei: ${ainda.map(x => x[0]).join(', ')}.)`); process.exit(1); }
}

// ---------- peças das etapas ----------
async function baixar(url, destino, bytes, sha) {
  if (existe(destino) && fs.statSync(destino).size === bytes) return false;
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(600000) });
  if (!r.ok) throw new Error(`download ${r.status}: ${url}`);
  const tmp = destino + '.parcial';
  await pipeline(Readable.fromWeb(r.body), fs.createWriteStream(tmp));
  if (fs.statSync(tmp).size !== bytes) { fs.unlinkSync(tmp); throw new Error(`arquivo veio com tamanho diferente: ${url}`); }
  if (sha && crypto.createHash('sha256').update(fs.readFileSync(tmp)).digest('hex') !== sha) { fs.unlinkSync(tmp); throw new Error(`arquivo não confere: ${url}`); }
  fs.renameSync(tmp, destino);
  return true;
}

/** Ambiente Python isolado. No Mac também cria Scripts/python.exe, para os mesmos caminhos valerem nos dois sistemas. */
function ambiente(pasta, pacotes, teste) {
  const py = path.join(pasta, WIN ? 'Scripts/python.exe' : 'bin/python');
  if (!existe(py)) rodar('uv', ['venv', '--quiet', '--python', '3.12', pasta]);
  if (!rodar(py, ['-I', '-c', teste], { tolerar: true }).ok) {
    rodar('uv', ['pip', 'install', '--quiet', '--python', py, ...pacotes]);
    rodar(py, ['-I', '-c', teste]);
  }
  if (WIN) return;
  const s = path.join(pasta, 'Scripts');
  fs.mkdirSync(s, { recursive: true });
  for (const n of ['python', 'rea-video']) {
    const a = path.join(s, n + '.exe');
    if (existe(path.join(pasta, 'bin', n)) && !fs.lstatSync(a, { throwIfNoEntry: false })) fs.symlinkSync(path.join('..', 'bin', n), a);
  }
}

// ---------- etapas (todas podem rodar de novo: só fazem o que falta) ----------
async function etapas(raiz) {
  const F = lerJson(path.join(raiz, 'instalador', 'fontes.json')), repos = path.join(FV, 'repositorios');
  const py = python(), pyRodar = (...a) => rodar(py[0], [...py.slice(1), ...a]);
  const npm = (cwd, ...a) => rodar('npm', [...a, '--no-audit', '--no-fund'], { cwd });

  await etapa('Pastas de trabalho e skills da GYO', () => {
    for (const p of ['vídeos-brutos', 'referências', 'processamento', 'exportação']) fs.mkdirSync(path.join(raiz, p), { recursive: true });
    if (!existe(path.join(CASA, 'Sounds', 'SFX'))) ligar(path.join(raiz, 'biblioteca', 'sfx'), path.join(CASA, 'Sounds', 'SFX'));
    return `${ligarSkills(raiz)} skills ligadas agora`;
  });
  await etapa('Skills públicas', () => {
    const ruins = [];
    F.repositorios.forEach((f, i) => {
      console.log(`   ${i + 1} de ${F.repositorios.length}: ${f.pasta}`);
      try { repositorio(f, path.join(repos, f.pasta)); } catch (e) { ruins.push(`${f.pasta} (${e.message})`); }
    });
    const r = pyRodar(path.join(raiz, 'instalador', 'instalar_skills.py')).saida.split('\n')[0];   // instala as que baixaram, mesmo se alguma falhou
    if (ruins.length) throw new Error(`${r} | não baixei: ${ruins.join('; ')}`);
    return r;
  });
  await etapa('HyperFrames (montagem)', () => {
    if (rodar('hyperframes', ['--version'], { tolerar: true }).saida !== F.hyperframes) rodar('npm', ['install', '-g', `hyperframes@${F.hyperframes}`]);
    const faltam = () => F.skills_hyperframes.filter(s => !existe(path.join(SKILLS, s)));
    if (faltam().length) rodar('npx', ['-y', 'skills', 'add', 'heygen-com/hyperframes', '-g', '-y', '-a', 'claude-code', '-s', ...faltam()]);
    if (faltam().length) throw new Error('faltaram skills: ' + faltam().join(', '));
  });
  await etapa('Three.js (cenas 3D)', () => instalarThree(F.three));
  await etapa('Transcrição (Whisper)', () => {
    ambiente(path.join(FV, 'whisperx'), ['faster-whisper==1.2.1', 'numpy'], 'import faster_whisper, numpy');
    if (!existe(path.join(FV, 'whisper'))) ligar(path.join(FV, 'whisperx'), path.join(FV, 'whisper'));
    return 'ok (o modelo de voz baixa sozinho no primeiro uso)';
  });
  await etapa('OpenMontage (direção)', () => {
    const om = path.join(repos, 'OpenMontageInc__OpenMontage');
    ambiente(path.join(om, '.venv'), ['-r', path.join(om, 'requirements.txt')], 'import yaml, pydantic');
    if (!existe(path.join(om, 'remotion-composer', 'node_modules', 'remotion'))) npm(path.join(om, 'remotion-composer'), 'install');
  });
  await etapa('Análise de referência (rea-video) e recorte de pessoa', async () => {
    const rv = path.join(FV, 'rea-video');
    repositorio(F.rea_video, rv);
    ambiente(path.join(rv, '.venv'), ['-e', rv, 'rapidocr-onnxruntime>=1.3,<2'], 'import cv2, numpy, PIL, onnxruntime, rea_video');
    await baixar(F.rvm.url, path.join(FV, 'modelos', 'rvm', 'rvm_mobilenetv3_fp32.onnx'), F.rvm.bytes, F.rvm.sha256);
  });
  await etapa('Análise de áudio (earshot)', () => {
    const bin = path.join(CASA, '.local', 'bin', WIN ? 'earshot.exe' : 'earshot');
    if (!existe(bin)) rodar('uv', ['tool', 'install', '--quiet', '--python', '3.12', `earshot[listen,measure,images,mcp] @ git+${F.earshot.repo}@${F.earshot.versao}`], { env: { UV_TOOL_BIN_DIR: path.dirname(bin) } });
    if (!existe(bin)) throw new Error('o programa não apareceu em ' + bin);
  });
  await etapa('Voz local de reserva (Kokoro)', () => {
    ambiente(path.join(FV, 'kokoro'), F.kokoro, 'import kokoro_onnx, soundfile');
    return 'ok (o modelo de voz baixa sozinho no primeiro uso)';
  });
  await etapa('Músicas', async () => {
    let n = 0;
    for (const m of F.musicas) if (await baixar(m.url, path.join(raiz, 'biblioteca', 'musica', 'mixkit', m.nome), m.bytes)) n++;
    return `${n} músicas baixadas agora`;
  });
  await etapa('B-roll (cerca de 1 GB na primeira vez)', async () => {
    const fila = F.broll.filter(b => b.url), ruins = [];
    let n = 0;
    await Promise.all([1, 2, 3, 4].map(async () => {
      for (let b; (b = fila.shift());) {
        try { if (await baixar(b.url, path.join(raiz, 'biblioteca', 'broll', 'mixkit', 'clips', b.nome), b.bytes)) n++; } catch { ruins.push(b.nome); }
      }
    }));
    if (ruins.length) throw new Error(`${ruins.length} clipes não baixaram: ${ruins.slice(0, 3).join(', ')}`);
    return `${n} clipes baixados agora`;
  });

  const fontes = crypto.createHash('sha256').update(fs.readFileSync(path.join(raiz, 'instalador', 'fontes.json'))).digest('hex');
  gravarJson(ESTADO, { ...lerJson(ESTADO), raiz, fontes: falhas.length ? 'incompleto' : fontes, em: new Date().toISOString() });
  console.log('\n' + '-'.repeat(60));
  if (falhas.length) { console.log('Terminou com pendências (rode o mesmo comando de novo para tentar só o que faltou):\n- ' + falhas.join('\n- ')); process.exitCode = 1; }
  else console.log('Tudo pronto.');
  console.log(`\nO ambiente está nesta pasta (ela vai abrir agora):\n  ${raiz}\n\nNo seu editor (Antigravity, VS Code ou Claude Code): Arquivo > Abrir pasta > escolha exatamente essa pasta.\nA pasta onde você rodou o comando é outra e fica vazia: não use ela.\nNa primeira vez: aceite confiar na pasta e nos plugins, e digite /mcp para entrar na ElevenLabs.\nDepois escreva "oi": o Claude mostra como editar o primeiro vídeo. O mesmo guia está em COMECE-AQUI.md.`);
  abrirPasta(raiz);
}

// ---------- comandos ----------
function pastaInstalada() {
  const local = path.resolve(AQUI, '..');                          // rodando de dentro do próprio ambiente
  if (existe(path.join(local, '.git')) && existe(path.join(local, 'maestro'))) return local;
  const e = lerJson(ESTADO);
  return e.raiz && existe(path.join(e.raiz, '.git')) ? e.raiz : null;
}

// usa sempre o instalador que acabou de chegar, não a cópia que o npx guardou
function continuar(raiz) {
  process.exitCode = rodar(process.execPath, [path.join(raiz, 'instalador', 'gyo.mjs'), '_etapas', raiz], { mostrar: true, tolerar: true }).ok ? 0 : 1;
}

async function cuidarDoCofre(raiz, fn = cofre.sincronizar) {
  console.log('\n• Cofre particular');
  try { console.log('   ' + await fn(raiz)); }
  catch (e) { console.log('   NÃO CONCLUÍDO: ' + e.message); process.exitCode = 1; }
}

async function instalar(destino) {
  programas();
  if (existe(destino) && fs.readdirSync(destino).length) {
    console.log(`A pasta já existe e não está vazia: ${destino}\nNão mexi nela. Rode de novo indicando outra pasta entre aspas, por exemplo: "${destino} 2"`);
    process.exit(1);
  }
  console.log(`\nBaixando o ambiente para ${destino}`);
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  if (!rodar('git', ['clone', '-c', 'core.longpaths=true', REPO, destino], { mostrar: true, tolerar: true }).ok) {
    console.log('Não consegui baixar. Confira a internet e rode o mesmo comando de novo.');
    process.exit(1);
  }
  gravarJson(ESTADO, { ...lerJson(ESTADO), raiz: destino, fontes: 'incompleto' });     // se parar no meio, o próximo comando continua daqui
  continuar(destino);
  if (!process.stdin.isTTY) return console.log('\nSe você tem um cofre particular, rode nesta pasta: node instalador/gyo.mjs cofre');
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const r = await rl.question('\nVocê já tem um cofre particular do GYO EDIT na sua conta do GitHub? Se não sabe o que é, responda n. (s/n) ');
  rl.close();
  if (/^s/i.test(r)) await cuidarDoCofre(destino, cofre.conectar);
}

async function atualizar(raiz) {
  programas();
  gravarJson(ESTADO, { ...lerJson(ESTADO), raiz });                // para o npx achar o ambiente de qualquer pasta, mesmo se parar no meio
  const r = rodar('git', ['-C', raiz, 'pull', '--ff-only'], { tolerar: true });
  console.log(r.ok ? 'A versão mais nova já está neste computador.' : `Não consegui buscar a versão nova (mudanças locais não enviadas ou sem acesso): ${r.erro.split('\n')[0]}\nSigo completando o que falta.`);
  continuar(raiz);
  if (cofre.temCofre(raiz)) await cuidarDoCofre(raiz);
}

async function enviar(raiz, texto) {
  const git = (...a) => rodar('git', ['-C', raiz, '-c', 'core.quotepath=false', ...a]);
  git('add', '-A');
  const total = git('diff', '--cached', '--name-status').saida;
  const arquivos = git('diff', '--cached', '--name-only', '--diff-filter=d', '-z').saida.split('\0').filter(Boolean);
  if (!total && !git('log', '--oneline', '@{u}..').saida) return console.log('Nada novo para enviar.');
  const chave = /(sk_[A-Za-z0-9]{20,}|sk-[\w-]{20,}|npm_[A-Za-z0-9]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AIza[\w-]{30,}|xox[bp]-[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)/;
  const ruins = arquivos.flatMap(a => {
    const p = path.join(raiz, a), t = fs.statSync(p).size;
    if (t > 50e6) return [`${a}: grande demais (${Math.round(t / 1e6)} MB)`];
    return t < 5e6 && chave.test(fs.readFileSync(p, 'latin1')) ? [`${a}: parece ter senha ou chave de acesso`] : [];
  });
  if (ruins.length) { git('reset', '--quiet'); console.log('NÃO enviei nada:\n- ' + ruins.join('\n- ')); process.exitCode = 1; return; }
  if (total) {
    console.log('Vai para todos os computadores:\n' + total);
    if (!args.includes('--sim')) {
      const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
      const r = await rl.question('\nEnviar? (s/n) ');
      rl.close();
      if (!/^s/i.test(r)) { git('reset', '--quiet'); return console.log('Nada foi enviado.'); }
    }
    git('commit', '--quiet', '-m', texto || 'Melhorias no ambiente');
  }
  if (!rodar('git', ['-C', raiz, 'pull', '--rebase', '--quiet'], { tolerar: true }).ok) {
    rodar('git', ['-C', raiz, 'rebase', '--abort'], { tolerar: true });
    console.log('Não consegui juntar com a versão dos outros (sem acesso, ou alguém mudou os mesmos trechos). Suas mudanças estão salvas neste computador; peça ajuda ao Claude.');
    process.exitCode = 1; return;
  }
  const p = rodar('git', ['-C', raiz, 'push', '--quiet'], { tolerar: true });
  if (!p.ok) {
    console.log('O GitHub não aceitou o envio. Só o dono do projeto envia mudanças; as suas estão salvas neste computador.\n' + p.erro.split('\n')[0]);
    process.exitCode = 1; return;
  }
  console.log('Enviado. Os outros recebem ao abrir o Claude na pasta.');
}

function conferir(raiz) {
  const py = python();
  if (!py) { console.log('Python não encontrado.'); process.exit(1); }
  process.exitCode = rodar(py[0], [...py.slice(1), path.join(raiz, 'maestro', 'ferramentas', 'preflight.py')], { mostrar: true, tolerar: true }).ok ? 0 : 1;
}

const raiz = pastaInstalada();
const precisa = () => { if (!raiz) { console.log('O ambiente ainda não está instalado neste computador.'); process.exit(1); } return raiz; };
if (comando === '_etapas') await etapas(path.resolve(args[0]));
else if (['ajuda', '--help', '-h'].includes(comando)) console.log(AJUDA);
else if (comando === 'enviar') {
  await enviar(precisa(), args.filter(a => a !== '--sim').join(' '));
  if (cofre.temCofre(raiz)) await cuidarDoCofre(raiz);
}
else if (comando === 'cofre') await cuidarDoCofre(precisa(), args[0] === 'criar' ? r => cofre.criar(r, args.slice(1)) : cofre.conectar);
else if (comando === 'conferir') conferir(precisa());
else if (comando === 'atualizar' || (!comando && raiz)) await atualizar(precisa());
else await instalar(path.resolve(comando || path.join(CASA, 'Documents', 'GYO EDIT')));
