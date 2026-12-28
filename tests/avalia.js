// Diz o que o corretor da app responde agora a uma lista de respostas (lida do stdin, em JSON):
// [{"historia": "treino", "pergunta": 3, "resposta": "..."}] (pergunta a contar de 0). Usado por tests/revisao.py.
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
const pick = a => a[0];
eval(html.slice(html.indexOf('const base='), html.indexOf('function snap()')).replace(/^const /gm, 'var '));
const stories = JSON.parse(fs.readFileSync(path.join(raiz, 'stories.json'), 'utf8'));
const lista = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(lista.map(c => {
  const st = stories.find(s => s.id === c.historia), q = st && st.qs[c.pergunta];
  if (!q) return { ...c, agora: 'pergunta não existe' };
  if (['txt', 'num', 'hora'].includes(q.t)) {
    /* o mesmo que a app faz: frase completa (se a pergunta tiver "frase") e depois o conteúdo */
    const r = corrige(q, c.resposta, true, nomesDe(st));
    return { ...c, tipo: q.t, agora: r.estado === 'espera' ? 'pede para corrigir' : r.estado, retorno: r.feedback || '', certa: q.model || q.a };
  }
  return { ...c, tipo: q.t, agora: 'escolha múltipla' };
}), null, 1));
