// Lê a vitrine de uma loja Shopee aberta na aba "Todos os produtos". Rodar no navegador.
// 1ª página: rodar este arquivo inteiro. Próximas: await window.ler(true)  (clica na seta e lê)
// Devolve id|V ou -|vendidos|nota (V = tem o símbolo de play; nota 0 = produto sem nota própria).
// As linhas completas, com nome no fim, ficam em window.__L: pedir de 15 em 15, por causa do limite de 1.000 caracteres.
window.ler = async (prox) => {
  document.documentElement.style.scrollBehavior = 'auto';
  const C = () => [...document.querySelectorAll('.shop-search-result-view a')].filter(a => /-i\.\d+\.\d+/.test(a.getAttribute('href') || ''));
  const h = () => C()[0]?.getAttribute('href'), w = t => new Promise(r => setTimeout(r, t));
  if (prox) {
    const a = h(); document.querySelector('.shopee-mini-page-controller__next-btn').click();
    for (let i = 0; i < 30 && (!h() || h() === a); i++) await w(400);
    await w(1200);
  }
  for (const a of C()) { a.scrollIntoView({ block: 'center' }); await w(60); }
  await w(1200);
  window.__L = C().map(a => {
    const id = a.getAttribute('href').match(/-i\.(\d+)\.(\d+)/), im = a.querySelector('img'), p = im.getBoundingClientRect(), t = a.innerText; window.__shop = id[1];
    const v = [...a.querySelectorAll('div')].some(e => { if (getComputedStyle(e).backgroundImage === 'none') return false; const r = e.getBoundingClientRect(); return r.width >= 12 && r.width <= 40 && r.right > p.right - 20 && r.bottom > p.bottom - 20 && r.bottom <= p.bottom + 2; });
    return [id[2], v ? 'V' : '-', ((t.match(/([\d.,]+\s*(mil)?)\+?\s*Vendido/i) || [])[1] || '0').trim(), (t.match(/(?:^|\n)\s*([1-5]\.\d)\s*(?=\n|$)/) || [])[1] || '0', (im.alt || '').replace(/[^\wÀ-ú ]/g, '').slice(0, 42)].join('|');
  });
  const g = c => document.querySelector('.shopee-mini-page-controller__' + c)?.innerText || '1';
  return 'loja ' + window.__shop + ' pagina ' + g('current') + ' de ' + g('total') + ' itens ' + window.__L.length + '\n' + window.__L.map(x => x.split('|').slice(0, 4).join('|')).join('\n');
};
await window.ler(false)
