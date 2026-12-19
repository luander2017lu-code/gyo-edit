// Ao abrir o Claude nesta pasta: busca a versão nova. Nunca trava a sessão nem sobrescreve trabalho local.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { rodar, ligarSkills, lerJson, ESTADO, existe } from './lib.mjs';

const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
try {
  const git = (...a) => rodar('git', ['-C', raiz, ...a], { tolerar: true, timeout: 25000, env: { GIT_TERMINAL_PROMPT: '0', GCM_INTERACTIVE: 'never' } });
  if (existe(path.join(raiz, '.git')) && git('remote').saida) {
    const antes = git('rev-parse', 'HEAD').saida, r = git('pull', '--ff-only', '--quiet'), depois = git('rev-parse', 'HEAD').saida;
    if (!r.ok) console.log('GYO EDIT: não consegui atualizar agora (sem internet ou com mudanças locais ainda não enviadas). Trabalhando com a versão deste computador. Avise o operador em uma linha.');
    else if (antes !== depois) {
      ligarSkills(raiz);
      const mudancas = git('log', '--format=- %s', `${antes}..${depois}`).saida.split('\n').slice(0, 8).join('\n');
      console.log(`GYO EDIT atualizado agora. Mudanças:\n${mudancas}\nReleia CLAUDE.md e maestro/PROCESSO-VIDEO.md, que podem ter mudado.`);
    }
    const h = crypto.createHash('sha256').update(fs.readFileSync(path.join(raiz, 'instalador', 'fontes.json'))).digest('hex');
    const e = lerJson(ESTADO);
    if (e.fontes && e.fontes !== h) console.log('GYO EDIT: faltam ferramentas neste computador. Peça ao operador para rodar no terminal, nesta pasta: node instalador/gyo.mjs atualizar');
  }
} catch (e) { console.log(`GYO EDIT: a atualização automática falhou (${e.message}).`); }
