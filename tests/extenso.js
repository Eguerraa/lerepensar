// Testa os números por extenso (numExtenso, porExtenso e avisoNumero do index.html). Uso: node tests/extenso.js
const fs=require('fs'),path=require('path');const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const {numExtenso,porExtenso,avisoNumero}=new Function('const pick=a=>a[0];'+html.slice(html.indexOf('const base='),html.indexOf('function snap()'))+'\nreturn {numExtenso,porExtenso,avisoNumero};')();
let f=0;const ig=(a,b,m)=>{const ok=a===b;f+=!ok;if(!ok)console.log('FALHA',m,'|',a,'| esperado:',b)};
/* todos os números até 100, nos dois sentidos */
for(let n=2;n<=100;n++)for(const fem of [false,true])ig(numExtenso('Tem '+porExtenso(n,fem)+' coisas.',n),'Tem '+n+' coisas.','ida e volta '+n);
for(const [a,b,c] of [['mil','1000'],['mil e duzentos','1200'],['dois mil e trinta e cinco','2035'],['três mil e quinhentos','3500'],['cento e setenta','170'],['novecentos e noventa e nove','999'],
  ['três e quatro são sete','3 e 4 são 7'],['vinte e três e quatro','23 e 4'],['um gato e duas gatas','um gato e 2 gatas'],['falta um euro','falta 1 euro',1],['Tem 3 gatos e dois cães','Tem 3 gatos e dois cães'],['vinte, e dois','20, e 2'],['nada','nada']])ig(numExtenso(a,c),b,a);
const q=(a,unit)=>({t:'num',a,unit}),av=(...x)=>avisoNumero(...x);
ig(av('portugues',q(3,'personagens'),'Falam 3 personagens.'),'Atenção: numa frase, escreve o número por extenso: «três personagens».','aviso');
ig(av('estudo',q(2,'horas'),'Faltaram 2 horas.'),'Atenção: numa frase, escreve o número por extenso: «duas horas».','aviso feminino');
ig(av('estudo',q(2,'vasos'),'Foram regados 2.'),'Atenção: numa frase, escreve o número por extenso: «dois vasos».','número antes do ponto');
for(const x of [['portugues',q(3,'personagens'),'Falam três personagens.'],['matematica',q(24,'cromos'),'Comprou 24 cromos.'],['portugues',q(6,'de agosto'),'Foi no dia 6 de agosto.'],['estudo',q(170,'vezes'),'Bate 170 vezes.'],['estudo',q(2035,''),'Em 2035.'],['portugues',q(3,'dias'),'Passaram 13 dias.']])ig(av(...x),'','sem aviso: '+x[2]);
console.log(f?f+' falhas':'tudo OK');process.exit(f?1:0);
