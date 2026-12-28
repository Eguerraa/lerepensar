// Testa o corretor das respostas escritas (gradeText do index.html) com os casos de tests/casos.json.
// Uso: node tests/corretor.js            (todos os casos)
//      node tests/corretor.js pipoca     (só uma história)
// Cada caso: [id da história, número da pergunta a contar de 1, "resposta", esperado]
// esperado: "certo" | "parcial" | "errado" (o conteúdo);
//   "fragmento": não é frase completa; da 1.ª vez pede para corrigir sem contar tentativa, da 2.ª conta como errado;
//   "pontuacao": falta a maiúscula ou o ponto final, pede para corrigir sem contar tentativa;
//   "espera": outro pedido sem contar tentativa (por exemplo, o número por extenso).
// Perguntas de texto, número e horas.
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
const pick = a => a[0];
eval(html.slice(html.indexOf('const base='), html.indexOf('function snap()')).replace(/^const /gm, 'var '));
const stories = JSON.parse(fs.readFileSync(path.join(raiz, 'stories.json'), 'utf8'));
const casos = JSON.parse(fs.readFileSync(path.join(__dirname, 'casos.json'), 'utf8')).filter(c => !process.argv[2] || c[0] === process.argv[2]);
let falhas = 0;
for (const [id, n, resp, esperado] of casos) {
  const st = stories.find(s => s.id === id);
  const q = st && st.qs[n - 1];
  if (!q || !['txt', 'num', 'hora'].includes(q.t)) { falhas++; console.log(`FALHA ${id} q${n}: não é uma pergunta de escrever`); continue; }
  /* perguntas ainda sem frase completa: só o conteúdo, como antes */
  const r = q.t === 'txt' && !q.frase ? (g => ({ estado: g.parcial ? 'parcial' : g.certo ? 'certo' : 'errado', feedback: g.feedback }))(gradeText(q, resp)) : corrige(q, resp, false, nomesDe(st));
  let obtido = r.estado;
  if (r.estado === 'espera') obtido = r.fragmento ? 'fragmento' : /maiúscula|ponto final/i.test(r.feedback) ? 'pontuacao' : 'espera';
  /* um fragmento, da segunda vez, conta como errado */
  if (obtido === 'fragmento' && corrige(q, resp, true, nomesDe(st)).estado !== 'errado') obtido = 'fragmento sem contar à 2.ª';
  if (obtido !== esperado) { falhas++; console.log(`FALHA ${id} q${n} [${esperado}→${obtido}] "${resp}" | ${r.feedback || ''}`); }
}
/* o modelo e os exemplos das perguntas com frase completa têm de passar no corretor */
let modelos = 0;
if (!process.argv[2]) for (const st of stories) st.qs.forEach((q, k) => {
  if (!q.frase) return;
  for (const x of [q.model, ...(q.t === 'txt' ? q.exemplos || [] : [])]) {
    modelos++; const r = corrige(q, x, false, nomesDe(st));
    if (!['certo', 'parcial'].includes(r.estado)) { falhas++; console.log(`FALHA ${st.id} q${k + 1} modelo ou exemplo [${r.estado}] "${x}" | ${r.feedback || ''}`); }
  }
});
console.log(`${casos.length + modelos - falhas}/${casos.length + modelos} casos certos (${modelos} modelos e exemplos)`);
process.exit(falhas ? 1 : 0);
