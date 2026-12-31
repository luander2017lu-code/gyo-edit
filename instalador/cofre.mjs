// Cofre: projeto PRIVADO na conta do GitHub da própria pessoa (<conta>/gyo-edit-privado) com clientes escolhidos, aprendizados e memória do Claude.
// Os arquivos ficam no lugar de sempre; só o histórico mora em .cofre/ (separado do histórico público do ambiente).
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { WIN, CASA, existe, lerJson, gravarJson, rodar } from './lib.mjs';

const NOME = 'gyo-edit-privado', LISTA = 'conhecimento/cofre.json', MEM = '.cofre-memoria';
const SOLTOS = [LISTA, 'conhecimento/ecommerce', 'conhecimento/aviso.json', 'conhecimento/preferencias-operador.md', 'conhecimento/correcoes.md', 'conhecimento/roteiros-usados.json'];
export const temCofre = raiz => existe(path.join(raiz, '.cofre', 'HEAD'));
const memoria = raiz => path.join(CASA, '.claude', 'projects', path.resolve(raiz).replace(/[^A-Za-z0-9]/g, '-'), 'memory');

async function api(token, rota, o = {}) {
  const r = await fetch('https://api.github.com' + rota, { ...o, headers: { authorization: `Bearer ${token}`, accept: 'application/vnd.github+json', 'user-agent': 'gyo-edit' }, signal: AbortSignal.timeout(30000) });
  return { status: r.status, dados: await r.json().catch(() => ({})) };
}

/** Conta do GitHub já conectada neste computador; com {entrar:true}, abre a janela de login se não houver. O acesso nunca é mostrado nem gravado por aqui. */
async function conta({ entrar = false } = {}) {
  const pedir = janela => {
    const env = { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_INTERACTIVE: janela ? 'always' : 'never' };
    const cred = (acao, input) => spawnSync('git', ['credential', acao], { input, encoding: 'utf8', env, windowsHide: true, timeout: janela ? 300000 : 20000 });
    const r = cred('fill', 'protocol=https\nhost=github.com\n\n'), token = /^password=(.+)$/m.exec(r.stdout || '')?.[1]?.trim();
    return token && { token, guardar: () => cred('approve', r.stdout) };
  };
  const doGh = () => { const r = rodar('gh', ['auth', 'token'], { tolerar: true }); return r.ok && r.saida ? { token: r.saida } : null; };
  const validar = async c => {
    if (!c) return null;
    const r = await api(c.token, '/user');
    if (r.status !== 200) return null;
    c.guardar?.();
    return { login: r.dados.login, token: c.token };
  };
  const pronta = (await validar(doGh())) || (await validar(pedir(false)));
  if (pronta || !entrar) return pronta;
  console.log('\nVai abrir uma janela do GitHub. Entre com a conta dona do cofre e autorize.');
  if (WIN) return validar(pedir(true));
  if (!rodar('gh', ['--version'], { tolerar: true }).ok) rodar('brew', ['install', 'gh'], { mostrar: true, tolerar: true });
  rodar('gh', ['auth', 'login', '-h', 'github.com', '-p', 'https', '-w'], { mostrar: true, tolerar: true });
  return validar(doGh());
}

function gitDo(raiz, c) {
  // o acesso vai pelo ambiente do processo, nunca na linha de comando nem em arquivo
  const env = {
    GIT_DIR: path.join(raiz, '.cofre'), GIT_WORK_TREE: raiz, GIT_TERMINAL_PROMPT: '0', GIT_CONFIG_COUNT: '1',
    GIT_CONFIG_KEY_0: 'http.https://github.com/.extraheader', GIT_CONFIG_VALUE_0: 'AUTHORIZATION: basic ' + Buffer.from('x-access-token:' + c.token).toString('base64'),
  };
  return (args, o = {}) => rodar('git', ['-c', 'core.quotepath=false', '-c', 'core.autocrlf=false', '-c', 'core.longpaths=true', '-c', `user.name=${c.login}`, '-c', `user.email=${c.login}@users.noreply.github.com`, ...args], { cwd: raiz, env, ...o });
}

const arquivos = (d, base = d) => existe(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? arquivos(path.join(d, e.name), base) : [path.relative(base, path.join(d, e.name))]) : [];
const igual = (a, b) => existe(a) && existe(b) && fs.readFileSync(a).equals(fs.readFileSync(b));
function copiar(de, para) { fs.mkdirSync(path.dirname(para), { recursive: true }); fs.copyFileSync(de, para); }

/** Guarda cada arquivo byte a byte: as regras de quebra de linha do projeto público não valem no cofre. */
function iniciar(raiz, git, url) {
  git(['init', '--quiet', '-b', 'main']);
  fs.mkdirSync(path.join(raiz, '.cofre', 'info'), { recursive: true });
  fs.writeFileSync(path.join(raiz, '.cofre', 'info', 'attributes'), '* -text -filter\n');
  git(['remote', 'add', 'origin', url]);
}

/** Confere no GitHub que o cofre existe e é PRIVADO. Nada é enviado sem isso. */
async function repo(c) {
  const r = await api(c.token, `/repos/${c.login}/${NOME}`);
  if (r.status === 404) return null;
  if (r.status !== 200) throw new Error(`o GitHub respondeu ${r.status}; tente de novo mais tarde`);
  if (r.dados.private !== true) throw new Error(`o projeto ${c.login}/${NOME} está PÚBLICO. Não enviei nada: deixe-o privado no GitHub antes`);
  return `https://github.com/${c.login}/${NOME}.git`;
}

function preparar(raiz, git) {
  const m = memoria(raiz), copia = path.join(raiz, MEM), locais = arquivos(m);
  if (locais.length) {                                               // sem memória aqui (pasta nova ou outro caminho), não apaga a do cofre
    for (const a of locais) if (!igual(path.join(m, a), path.join(copia, a))) copiar(path.join(m, a), path.join(copia, a));
    for (const a of arquivos(copia)) if (!locais.includes(a)) fs.unlinkSync(path.join(copia, a));
  }
  const lista = (lerJson(path.join(raiz, LISTA)).clientes || []).map(x => `clientes/${x}`);
  const rastreados = git(['ls-files', '-z']).saida.split('\0').filter(Boolean);
  for (const p of [...lista, ...SOLTOS, MEM]) {
    const aqui = existe(path.join(raiz, p));
    if (!aqui && p.startsWith('clientes/')) { if (rastreados.some(r => r.startsWith(p + '/'))) console.log(`   ${p} não está neste computador; mantive a cópia do cofre`); continue; }
    if (aqui || rastreados.some(r => r === p || r.startsWith(p + '/'))) git(['add', '-A', '-f', '--', p]);
  }
  const chave = /(sk_[A-Za-z0-9]{20,}|sk-[\w-]{20,}|npm_[A-Za-z0-9]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)/;
  const ruins = git(['diff', '--cached', '--name-only', '--diff-filter=d', '-z']).saida.split('\0').filter(Boolean).flatMap(a => {
    const p = path.join(raiz, a), t = fs.statSync(p).size;
    if (t > 95e6) return [`${a}: grande demais para o GitHub`];
    return t < 5e6 && chave.test(fs.readFileSync(p, 'latin1')) ? [`${a}: parece ter senha ou chave de acesso`] : [];
  });
  if (ruins.length) { git(['reset', '--quiet'], { tolerar: true }); throw new Error('não enviei nada:\n   - ' + ruins.join('\n   - ')); }
}

function devolverMemoria(raiz, espelhar) {
  const m = memoria(raiz), copia = path.join(raiz, MEM), novos = arquivos(copia);
  if (!novos.length) return;
  const antes = path.join(raiz, '.cofre-antes', 'memoria');
  for (const a of novos) if (!igual(path.join(copia, a), path.join(m, a))) {
    if (!espelhar && existe(path.join(m, a))) copiar(path.join(m, a), path.join(antes, a));
    copiar(path.join(copia, a), path.join(m, a));
  }
  if (espelhar) for (const a of arquivos(m)) if (!novos.includes(a)) fs.unlinkSync(path.join(m, a));
}

/** Guarda o que mudou aqui, junta com o que veio de outro computador e envia. */
export async function sincronizar(raiz) {
  const c = await conta();
  if (!c) throw new Error('não há conta do GitHub conectada; rode: gyo-edit cofre');
  if (!(await repo(c))) throw new Error(`não achei o cofre na conta ${c.login}`);
  const git = gitDo(raiz, c);
  preparar(raiz, git);
  const mudou = git(['diff', '--cached', '--name-status']).saida;
  if (mudou) git(['commit', '--quiet', '-m', 'Cofre atualizado']);
  if (git(['ls-remote', '--heads', 'origin', 'main']).saida) {
    git(['fetch', '--quiet', 'origin', 'main']);
    if (!git(['rebase', '--quiet', 'origin/main'], { tolerar: true }).ok) {
      git(['rebase', '--abort'], { tolerar: true });
      throw new Error('o mesmo arquivo mudou em dois computadores. Nada se perdeu: o deste está salvo aqui e o outro está no cofre. Peça ajuda ao Claude');
    }
  }
  git(['push', '--quiet', '-u', 'origin', 'HEAD:main']);
  devolverMemoria(raiz, true);
  return mudou ? `${mudou.split('\n').length} arquivo(s) guardado(s) em ${c.login}/${NOME} (privado)` : 'já estava em dia';
}

/** Primeira vez neste computador: traz o cofre para as pastas certas. Arquivo diferente que já existia vai para .cofre-antes/, nunca é apagado. */
export async function conectar(raiz) {
  if (temCofre(raiz)) return sincronizar(raiz);
  const c = await conta({ entrar: true });
  if (!c) throw new Error('não consegui entrar no GitHub. Rode de novo: gyo-edit cofre');
  const url = await repo(c);
  if (!url) return `a conta ${c.login} ainda não tem cofre. Para criar: gyo-edit cofre criar <cliente> <cliente>`;
  const git = gitDo(raiz, c), pasta = path.join(raiz, '.cofre');
  try {
    iniciar(raiz, git, url);
    git(['fetch', '--quiet', 'origin', 'main']);
    const vem = git(['ls-tree', '-r', '-z', '--name-only', 'origin/main']).saida.split('\0').filter(Boolean);
    for (const a of vem) if (existe(path.join(raiz, a))) { copiar(path.join(raiz, a), path.join(raiz, '.cofre-antes', a)); fs.unlinkSync(path.join(raiz, a)); }
    git(['checkout', '--quiet', '-f', '-B', 'main', '--track', 'origin/main']);
    devolverMemoria(raiz, false);
    return `${vem.length} arquivos trazidos do cofre de ${c.login}`;
  } catch (e) { fs.rmSync(pasta, { recursive: true, force: true }); throw e; }
}

/** Cria o projeto privado e faz o primeiro envio. */
export async function criar(raiz, clientes) {
  if (temCofre(raiz)) throw new Error('este computador já tem cofre');
  const faltam = clientes.filter(x => !existe(path.join(raiz, 'clientes', x)));
  if (faltam.length) throw new Error('não achei em clientes/: ' + faltam.join(', '));
  const c = await conta({ entrar: true });
  if (!c) throw new Error('não consegui entrar no GitHub');
  if (await repo(c)) throw new Error(`a conta ${c.login} já tem cofre. Para trazer: gyo-edit cofre`);
  const r = await api(c.token, '/user/repos', { method: 'POST', body: JSON.stringify({ name: NOME, private: true, description: 'Dados particulares do GYO EDIT', has_wiki: false, has_projects: false }) });
  if (r.status !== 201 || r.dados.private !== true) throw new Error(`o GitHub não criou o cofre (${r.status} ${r.dados.message || ''})`);
  const git = gitDo(raiz, c);
  iniciar(raiz, git, `https://github.com/${c.login}/${NOME}.git`);
  gravarJson(path.join(raiz, LISTA), { clientes });
  return sincronizar(raiz);
}
