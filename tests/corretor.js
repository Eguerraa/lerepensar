// Testa o corretor das respostas escritas (gradeText do index.html) com os casos de tests/casos.json.
// Uso: node tests/corretor.js            (todos os casos)
//      node tests/corretor.js pipoca     (só uma história)
// Cada caso: [id da história, número da pergunta a contar de 1, "resposta", "certo" | "parcial" | "errado"]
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
  if (!q || q.t !== 'txt') { falhas++; console.log(`FALHA ${id} q${n}: não é uma pergunta escrita`); continue; }
  const r = gradeText(q, resp);
  const obtido = r.parcial ? 'parcial' : r.certo ? 'certo' : 'errado';
  if (obtido !== esperado) { falhas++; console.log(`FALHA ${id} q${n} [${esperado}→${obtido}] "${resp}" | ${r.feedback}`); }
}
console.log(`${casos.length - falhas}/${casos.length} casos certos`);
process.exit(falhas ? 1 : 0);
