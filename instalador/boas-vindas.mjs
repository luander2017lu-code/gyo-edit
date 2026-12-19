// Na primeira mensagem de cada pessoa neste computador, o Claude mostra o guia COMECE-AQUI.md. Só uma vez.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ESTADO, lerJson, gravarJson } from './lib.mjs';

try {
  const e = lerJson(ESTADO);
  if (!e.boasVindas) {
    const guia = fs.readFileSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'COMECE-AQUI.md'), 'utf8');
    console.log(`GYO EDIT: é a primeira mensagem desta pessoa neste computador. Comece a resposta mostrando o guia abaixo, completo e sem resumir. Se a mensagem dela já trouxer um pedido, atenda logo depois do guia. Se não, termine perguntando qual vídeo ela quer editar.\n\n${guia}`);
    gravarJson(ESTADO, { ...e, boasVindas: new Date().toISOString() });
  }
} catch (e) { console.error('boas-vindas: ' + e.message); }
