// Diz o que o corretor da app responde agora a uma lista de respostas (lida do stdin, em JSON):
// [{"historia": "treino", "pergunta": 3, "resposta": "..."}] (pergunta a contar de 0). Usado por tests/revisao.py.
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
const pick = a => a[0];
eval(html.slice(html.indexOf('const base='), html.indexOf('function snap()')).replace(/^const /gm, 'var '));
const fn = n => { const a = html.indexOf('function ' + n + '('); let d = 0, i = html.indexOf('{', a); for (; i < html.length; i++) { if (html[i] == '{') d++; if (html[i] == '}' && --d == 0) break } return html.slice(a, i + 1) };
eval(html.slice(html.indexOf('const lastPart='), html.indexOf('function parseNum(')).replace(/^const /gm, 'var ') + '\n' + fn('parseNum') + '\n' + fn('parseHora') + '\nglobalThis.parseNum=parseNum;globalThis.parseHora=parseHora;');
const stories = JSON.parse(fs.readFileSync(path.join(raiz, 'stories.json'), 'utf8'));
const lista = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(lista.map(c => {
  const st = stories.find(s => s.id === c.historia), q = st && st.qs[c.pergunta];
  if (!q) return { ...c, agora: 'pergunta não existe' };
  if (q.t === 'txt') { const r = gradeText(q, c.resposta); return { ...c, tipo: 'txt', agora: r.parcial ? 'parcial' : r.certo ? 'certo' : 'errado', retorno: r.feedback, modelo: q.model } }
  if (q.t === 'num') { const v = parseNum(c.resposta, q.unit || ''); return { ...c, tipo: 'num', agora: Math.abs(v - q.a) < 1e-9 ? 'certo' : 'errado', lido: v, certa: q.a } }
  if (q.t === 'hora') { const v = parseHora(c.resposta), [h, m] = q.a.split(':').map(Number); return { ...c, tipo: 'hora', agora: v === h * 60 + m ? 'certo' : 'errado', lido: v === null ? null : Math.floor(v / 60) + ':' + String(v % 60).padStart(2, '0'), certa: q.a } }
  return { ...c, tipo: q.t, agora: 'escolha múltipla' };
}), null, 1));
