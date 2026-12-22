// Testa a cópia do progresso (juntaCopia e limpaRes do index.html). Uso: node tests/copia.js
const fs=require('fs'),path=require('path');const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const pre=html.slice(html.indexOf('const ID=/'),html.indexOf('const copiaDe='));
const {juntaCopia}=new Function(pre+'\nreturn {juntaCopia,limpaRes};')();
let f=0;const ok=(c,m)=>{f+=!c;console.log(c?'OK   ':'FALHA',m)};
const res=(h,q,e)=>({historia:h,titulo:'T '+h,disciplina:'portugues',nivel:1,nome:'Ana',pontos:e*2,max:6,quando:q,estrelas:e,respostas:[{pergunta:'P?',resposta:'r',tentadas:['r'],certa:true,tentativas:1,pontos:2,ajuda:0,esperado:'r'}]});
const atual={nome:'Ana',estrelas:{pipoca:2,horta:1},resultados:[res('pipoca',100,2),res('horta',200,1)]};
const copia={app:'lerepensar',versao:1,feita:'2026-12-22T10:00:00Z',nome:'Outro',estrelas:{pipoca:1,horta:3,convite:2},resultados:[res('pipoca',100,2),res('convite',150,2),res('horta',300,3)]};
let j=juntaCopia(atual,copia);
ok(j&&j.estrelas.pipoca===2&&j.estrelas.horta===3&&j.estrelas.convite===2,'fica a melhor estrela de cada história');
ok(j.resultados.length===4,'resultados juntos sem repetidos ('+j.resultados.length+')');
ok(j.resultados.map(r=>r.quando).join()==='100,150,200,300','resultados por ordem de data');
ok(j.nome==='Ana','fica o nome do aparelho');
ok(juntaCopia({nome:'',estrelas:{},resultados:[]},copia).nome==='Outro','sem nome no aparelho, fica o da cópia');
ok(juntaCopia(atual,{app:'outra',resultados:[]})===null,'ficheiro de outra app é recusado');
ok(juntaCopia(atual,null)===null&&juntaCopia(atual,'texto')===null&&juntaCopia(atual,{app:'lerepensar'})===null,'ficheiro vazio ou sem resultados é recusado');
const muitos={app:'lerepensar',resultados:Array.from({length:300},(_,i)=>res('pipoca',1000+i,1))};
ok(juntaCopia(atual,muitos).resultados.length===200,'guarda só os 200 mais recentes');
ok(juntaCopia(atual,muitos).resultados.at(-1).quando===1299,'os mais recentes ficam');
const mau={app:'lerepensar',estrelas:JSON.parse('{"__proto__":3,"constructor":3,"<img>":3,"pipoca":99,"horta":"abc"}'),resultados:[
  {historia:'<script>',quando:1},{historia:'pipoca',quando:5,estrelas:99,pontos:'<b>',max:-4,titulo:{a:1},respostas:[{pergunta:'<img src=x onerror=alert(1)>',tentadas:'x',pontos:7,certa:'sim'}]},null,7]};
j=juntaCopia({nome:'',estrelas:{},resultados:[]},mau);
ok(Object.getPrototypeOf(j.estrelas)===Object.prototype&&!Object.keys(j.estrelas).includes('__proto__')&&j.estrelas.constructor===3,'chaves estranhas não mexem no objeto (constructor fica como chave normal)');
ok(j.estrelas.pipoca===3&&j.estrelas.horta===0&&!('<img>' in j.estrelas),'estrelas limitadas a 0..3 e ids válidos');
ok(j.resultados.length===1,'resultados inválidos ficam de fora');
const r=j.resultados[0];
ok(r.estrelas===3&&r.pontos===0&&r.max===0&&r.titulo==='','números e textos limpos');
ok(r.respostas[0].pontos===2&&Array.isArray(r.respostas[0].tentadas)&&r.respostas[0].tentadas.length===0&&!('certa' in r.respostas[0]),'respostas limpas');
console.log(f?f+' falhas':'tudo OK');process.exit(f?1:0);
