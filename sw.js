/* Ler e pensar sem internet.
   Páginas e stories.json: primeiro a rede (as histórias novas aparecem logo); sem rede, ou se a rede demorar mais de 4 s, usa o que está guardado.
   Imagens e ícones: usa o que está guardado e atualiza em segundo plano.
   Sempre que o stories.json chega da rede, guarda as imagens que faltarem, para todas as histórias abrirem sem internet.
   Os ficheiros de BASE têm de existir (o tests/estrutura.py confirma). */
const CACHE = 'lep-1';
const BASE = ['./', 'index.html', 'stories.json', 'manifest.json', 'icons/icone.svg', 'icons/icone-192.png', 'icons/icone-512.png',
  'icons/icone-mascara-512.png', 'icons/apple-touch-icon.png', 'img/capa.svg'];
const FONTES = /^https:\/\/fonts\.(googleapis|gstatic)\.com\//;

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE);
  await c.addAll(BASE.map(u => new Request(u, {cache: 'reload'})));
  const r = await c.match('stories.json');
  if (r) await imagens(c, await r.json().catch(() => null));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

async function imagens(c, lista) {
  if (!Array.isArray(lista)) return;
  const urls = [...new Set(lista.map(s => s && s.img).filter(x => typeof x === 'string' && /^[a-z0-9-]+$/.test(x)).map(x => 'img/' + x + '.svg'))];
  await Promise.all(urls.map(async u => {
    if (await c.match(u)) return;
    try { const r = await fetch(u); if (r.ok) await c.put(u, r); } catch (e) {}
  }));
}

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url), fonte = FONTES.test(r.url);
  if (!fonte && u.origin !== location.origin) return;
  const rede = fetch(r);
  /* guarda a resposta da rede (e as imagens que faltarem, se for o stories.json) sem atrasar a página;
     as cópias são feitas aqui, antes de a página ler a resposta */
  e.waitUntil(rede.then(resp => {
    if (!(fonte ? resp.ok || resp.type === 'opaque' : resp.ok && resp.type === 'basic')) return;
    const a = resp.clone(), b = u.pathname.endsWith('/stories.json') ? resp.clone() : null;
    return caches.open(CACHE).then(c => Promise.all([c.put(r, a), b && b.json().then(d => imagens(c, d))]));
  }).catch(() => {}));
  e.respondWith(fonte || /\.(svg|png)$/.test(u.pathname) ? guardadoPrimeiro(r, rede, fonte) : redePrimeiro(r, rede));
});

async function guardadoPrimeiro(r, rede, fonte) {
  const g = await (await caches.open(CACHE)).match(r, {ignoreSearch: !fonte});
  return g || rede;
}

async function redePrimeiro(r, rede) {
  const primeiro = await Promise.race([rede.catch(() => null), new Promise(ok => setTimeout(ok, 4000, null))]);
  if (primeiro) return primeiro;
  const c = await caches.open(CACHE);
  const g = (await c.match(r, {ignoreSearch: true})) || (r.mode === 'navigate' ? (await c.match('./')) || (await c.match('index.html')) : undefined);
  return g || rede;
}
