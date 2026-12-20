// Testa os leitores de números e de horas (parseNum e parseHora do index.html).
// Uso: node tests/leitores.js
const fs=require('fs'),path=require('path');const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const pick=n=>{const a=html.indexOf('function '+n+'(');let d=0,i=html.indexOf('{',a);for(;i<html.length;i++){if(html[i]=='{')d++;if(html[i]=='}'&&--d==0)break}return html.slice(a,i+1)};
const pre=html.slice(html.indexOf('const lastPart='),html.indexOf('function parseNum('));
eval(pre.replace(/^const /,'var ')+'\n'+pick('parseNum')+'\n'+pick('parseHora')+'\nglobalThis.parseNum=parseNum;globalThis.parseHora=parseHora;');
const N=[["24",24],["24 cromos",24],["0,75",0.75],["0,75 €",0.75],["1,95 euros",1.95],["4 x 6 = 24",24],["4x6=24 ovos",24],["6 x 7 = 42",42],["4 x 6 dá 24",24],
 ["são 24 ovos",24],["3 500",3500],["3.500 gramas",3500],["1 000 metros",1000],["2 euros e 35",2.35],["2 euros e 35 cêntimos",2.35],["2 € e 5 cêntimos",2.05],
 ["5 - 3,45 = 1,55",1.55],["1.55",1.55],["42 patas",42],["14 dias",14],["600 metros",600],["-",NaN],["três",NaN],["24 = 4 x 6",24],["metade da pizza 4",4],["6 semanas são 42 dias",42],["7 + 7 = 14",14],["fica 24",24],["ficam 6 rebuçados",6],["sobram 6 porque 30 - 24 = 6",6]];
const H=[["18h45","18:45"],["18:45","18:45"],["18 e 45","18:45"],["18 horas e 45","18:45"],["17h30 + 1h15 = 18h45","18:45"],["17h30 mais 1h15 dá 18h45","18:45"],["15h30","15:30"],["às 15h30","15:30"],["18 e meia","18:30"],["9 e um quarto","9:15"],["18h","18:00"],["10.20","10:20"],["10 menos um quarto","9:45"],["um quarto para as 10","9:45"],["10 para as 10","9:50"],["10 menos 5","9:55"],["5 para as 10","9:55"],["às 10 menos um quarto","9:45"],["9h45","9:45"],["9h e 45","9:45"],["9 h e 45 minutos","9:45"],["18h e 30","18:30"]];
let f=0;
for(const[v,e]of N){const r=parseNum(v,/euro|€|cent/.test(v)?'euros':'');const ok=(isNaN(e)&&isNaN(r))||Math.abs(r-e)<0.001;f+=!ok;console.log((ok?'OK   ':'FALHA'),'num ',JSON.stringify(v),'->',r)}
for(const[v,e]of H){const r=parseHora(v);const[a,b]=e.split(':').map(Number);const ok=r===a*60+b;f+=!ok;console.log((ok?'OK   ':'FALHA'),'hora',JSON.stringify(v),'->',r===null?null:Math.floor(r/60)+':'+String(r%60).padStart(2,'0'))}
console.log(f?f+' falhas':'tudo OK');process.exit(f?1:0);
