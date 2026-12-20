# Ler e pensar: contexto do projeto

## Objetivo

Aplicação web para o filho do Emanuel (3.º ano, Portugal) treinar a interpretação de textos e de problemas de matemática. A criança lê uma história ilustrada e responde a perguntas. Cada resposta é corrigida na hora, com pontos, estrelas, parabéns ou "tenta outra vez". Se não souber, pede ajuda passo a passo. O Emanuel quer acrescentar histórias com o Claude ao longo do tempo.

Todo o texto da aplicação é em português de Portugal (pequeno-almoço, autocarro, cromos, euros com vírgula: 0,75 €).

## Estado atual

O site está publicado no GitHub Pages desde 2026-12-20. Tem 26 histórias (12 textos e 14 problemas). As 20 histórias acrescentadas a 2026-12-20 foram escritas por agentes e revistas por uma professora de Português, um professor de Matemática, um revisor de ilustrações e dois validadores do corretor, que testaram mais de 400 respostas inventadas às cegas.

- Repositório público: `https://github.com/Eguerraa/lerepensar`, branch `main`.
- Site: `https://eguerraa.github.io/lerepensar/` (GitHub Pages, branch `main`, pasta `/`). Cada push para `main` publica de novo em cerca de um minuto.
- Os commits deste repositório usam o email noreply do GitHub (`git config user.email` local), para não expor o email de trabalho.
- Versão local para a rede de casa: `python3 -m http.server 8000 --bind 0.0.0.0` na pasta do projeto, depois `http://<IP do Mac>:8000/` noutro aparelho.

Falta fazer:

1. Em curso (plano aprovado a 2026-12-20): 15 histórias de Estudo do Meio (corpo humano, animais e plantas, 5 por nível), mais 10 de Português (poema, texto dramático, banda desenhada, notícia, carta, texto descritivo, conto tradicional, vocabulário pelo contexto) e mais 10 de Matemática (temas das Aprendizagens Essenciais de 2026 que ainda faltam; ajuda pelas fases do livro PLIM! Aprendo a Resolver Problemas: o que sabes, o que te perguntam, escolhe uma estratégia, confirma). Mesmo processo de autores, professores revisores, revisor de ilustrações e validadores do corretor.
2. Limpeza: a pasta antiga `~/Dev/ler-e-pensar` (versão Docker abandonada) tem uma chave SSH em `.deploy/` que já não é precisa. Perguntar ao Emanuel antes de apagar. Se a chave `claude-ler-e-pensar` chegou a ser autorizada na máquina Spaceship, deve ser retirada de lá.

## Ficheiros

- `index.html`: a aplicação inteira, num ficheiro só (HTML, CSS e JavaScript simples, sem build nem dependências). Fontes Baloo 2 e Nunito do Google Fonts.
- `stories.json`: histórias, perguntas, soluções, passos de ajuda e dados do corretor.
- `img/*.svg`: ilustrações estilo livro infantil, 640×400, uma por história, mais `capa.svg` para a página inicial.
- `tests/`: testes. `node tests/corretor.js` corre os casos de `tests/casos.json` contra o corretor das respostas escritas. `node tests/leitores.js` testa a leitura de números e horas. `python3 tests/estrutura.py` valida o `stories.json` e as imagens. `python3 tests/browser.py` (com o servidor local ligado e Playwright instalado) joga todas as histórias no browser com as respostas certas.
- `README.md`: resumo para quem visitar o repositório.
- `.nojekyll`: para o GitHub Pages servir os ficheiros tal como estão.

## Como funciona a aplicação

- Menu inicial: nome da criança, três cartões de disciplina (Português, Matemática, Estudo do Meio) com as estrelas e o nível de cada uma, e as últimas histórias feitas. Uma disciplina sem histórias aparece como "Em breve". As disciplinas estão em `AREAS` no `index.html`.
- Página da disciplina: histórias agrupadas por nível, estrelas por história, botão "Mudar de disciplina".
- Níveis: 1 Fácil, 2 Médio, 3 Difícil (campo `lv`), contados dentro de cada disciplina. Um nível abre quando todas as histórias do nível anterior, da mesma disciplina, têm pelo menos 2 estrelas. Ao desbloquear aparece, por exemplo: "Passaste o nível Fácil de Português! Agora vamos melhorar um bocadinho: o nível Médio está desbloqueado."
- Pontos por pergunta: 2 à primeira tentativa, 1 à segunda, 0 depois. Com ajuda, no máximo 1 ponto. À terceira tentativa errada mostra a resposta certa (nas escritas, "Uma boa resposta seria: …"). As estrelas da história são `round(pontos / máximo × 3)`.
- "Preciso de ajuda": cada clique mostra mais um passo do campo `ajuda`.
- "Ouvir a história": `speechSynthesis` do browser, com voz pt-PT se existir.
- Progresso e resultados ficam no `localStorage` do browser (chaves `lep-v1` e `lep-resultados`). Não há base de dados central.

## Esquema do `stories.json`

Lista de histórias:

```json
{
  "id": "cromos",
  "lv": 1,
  "title": "Os cromos da Maria",
  "kind": "Problema",
  "area": "matematica",
  "img": "cromos",
  "text": ["parágrafo 1", "parágrafo 2"],
  "qs": [ ...perguntas ]
}
```

`kind` é a etiqueta do cartão: "Texto", "Problema" ou "Estudo do Meio". `area` é a disciplina: "portugues", "matematica" ou "estudo". `img` é o nome do ficheiro em `img/` sem `.svg`.

Tipos de pergunta (todas têm `t`, `q` e `ajuda`, uma lista de passos):

| `t` | Campos próprios | Correção |
|---|---|---|
| `mc` | `o` (opções), `a` (índice da certa) | escolha |
| `num` | `a` (número), `unit` | lê o número: "24", "24 cromos", "0,75", "3 500". Se a criança escrever a conta ("6 x 7 = 42", "24 = 4 x 6", "6 semanas são 42 dias"), lê o lado do "=" (ou "dá", "deu", "são", "fica") que não tem conta. Com `unit` em euros, aceita "1 euro e 55 cêntimos", "1€55", "1 e 55" e "155 cêntimos". Por extenso ("três") não lê e pede algarismos sem contar tentativa |
| `hora` | `a` ("18:45") | aceita "18h45", "18:45", "18 e 45", "18 horas e 45", "18 e meia", "meio-dia", e a conta "17h30 + 1h15 = 18h45". Se não perceber a hora, pede o formato sem contar tentativa |
| `txt` | `model`, `conceitos`, `minimo`, `exemplos` | corretor local, ver abaixo |

Pergunta escrita:

```json
{
  "t": "txt",
  "q": "Quem comeu mais pizza? Explica porquê.",
  "model": "Foi o pai, porque comeu metade da pizza, que são 4 fatias, e o Pedro só comeu 2 e a irmã 1.",
  "minimo": 2,
  "conceitos": [
    { "nome": "foi o pai", "essencial": true, "palavras": ["pai"], "pista": "Quem comeu metade da pizza?" },
    { "nome": "comeu metade ou 4 fatias", "palavras": ["metade", "4", "quatro", "mais fatias", "meia pizza", "meia"], "pista": "Quantas fatias comeu essa pessoa? Compara com os outros." }
  ],
  "exemplos": ["O pai porque comeu metade que são 4 fatias"],
  "ajuda": ["passo 1", "passo 2"]
}
```

## Corretor das respostas escritas (`gradeText` no `index.html`)

A decisão é sempre imediata, certo ou errado. O Emanuel recusou explicitamente as respostas "por corrigir mais tarde".

1. Normaliza o texto: minúsculas, sem acentos, "+" passa a "mais". As palavras são procuradas em duas versões da resposta: uma com as horas juntas ("1 hora e 15", "17h e 30", "17 e 30" passam a "1h15", "17h30") e outra sem essa junção e com as unidades coladas separadas ("1h" passa a "1 hora", "15min" a "15 minutos"), para não perder "1 hora" nem "15 minutos".
2. Se a resposta for quase igual à pergunta: errado ("Copiaste a pergunta…").
3. Para cada conceito, procura qualquer uma das `palavras`. Aceita erros de ortografia (distância de Levenshtein 1 em palavras com 5 a 7 letras, 2 em palavras com 8 ou mais), variações no fim da palavra (molhado, molhada, molhados) e expressões de várias palavras. Palavras com 3 letras ou menos só contam se forem exatamente iguais. Números só contam se forem iguais ou tiverem a unidade colada ("15min", "18h45min", "200m" batem com "15", "18h45", "200"). Este último ponto foi um erro real: uma resposta certa do treino com "15min" deu errado.
4. Se faltar um conceito com `"essencial": true`: errado, com a pista desse conceito.
5. Certo e completo se encontrar pelo menos `minimo` conceitos, ou se a semelhança com o `model` ou os `exemplos` (Dice de trigramas) for de 0,62 ou mais.
6. Parcial se tiver os essenciais e pelo menos um conceito, sem chegar ao `minimo`. Conta como certa, com os pontos todos (decisão do Emanuel), e mostra "Está certo! Uma resposta completa seria assim: " seguido do `model`.
7. Caso contrário, errado, com a `pista` do primeiro conceito em falta ("Quase!" se encontrou algum conceito, "Ainda não." se não encontrou nenhum).

Regra para as perguntas escritas: se o corretor espera uma justificação, a pergunta tem de a pedir de forma explícita ("Explica porquê.", "Que conta fizeste e com que números?", "O que é e para que serve?"). Foi o erro corrigido em dezembro de 2026: a pergunta da Pipoca só perguntava o que a avó quis dizer e o corretor exigia que a criança dissesse que o Tomás ficou molhado. Marcar como `essencial` o conceito sem o qual a resposta está errada (quem, o quê). A justificação não é essencial. Se a pergunta tem duas partes igualmente válidas, nenhuma é essencial.

Casos testados: "o tomas tambem ficou todo molhdo" dá certo. "Que o Tomás também precisa de tomar banho" dá parcial. "que eles foram ao parque" dá errado, com a pista "Quem mais precisa de banho, além da Pipoca?". "a irmã porque comeu metade da pizza" dá errado (falta o pai, que é essencial).

## Histórias atuais

| Nível | id | Título | Tipo |
|---|---|---|---|
| 1 | pipoca | O Tomás e a Pipoca | Texto |
| 1 | cromos | Os cromos da Maria | Problema |
| 1 | horta | A horta da avó Rosa | Texto |
| 1 | macas | As maçãs do lanche | Problema |
| 1 | convite | O convite da Leonor | Texto |
| 1 | mealheiro | O mealheiro do Rui | Problema |
| 1 | novelo | O Bolinhas e o novelo | Texto |
| 1 | ovos | Os ovos da quinta | Problema |
| 2 | golfinhos | Os golfinhos | Texto |
| 2 | pizza | A pizza do jantar | Problema |
| 2 | abelhas | As abelhas | Texto |
| 2 | festa | A festa de anos | Problema |
| 2 | panquecas | A receita das panquecas | Texto |
| 2 | calendario | As férias da Páscoa | Problema |
| 2 | apagao | A noite em que faltou a luz | Texto |
| 2 | corrida | A corrida da escola | Problema |
| 2 | carta | Uma carta para o avô | Texto |
| 2 | sumos | O sabor preferido | Problema |
| 3 | treino | O treino de futebol | Problema |
| 3 | visita | A visita de estudo | Problema |
| 3 | amendoeiras | A lenda das amendoeiras | Texto |
| 3 | mercado | As compras no mercado | Problema |
| 3 | tartaruga | A tartaruga que voltou ao mar | Texto |
| 3 | canteiro | O canteiro da escola | Problema |
| 3 | cigarra | A cigarra e a formiga | Texto |
| 3 | mochilas | O peso das mochilas | Problema |

Os níveis ficaram com 8, 10 e 8 histórias. O professor de Matemática trocou de nível `sumos` (para o 2) e `mercado` (para o 3).

## Como acrescentar uma história

1. Juntar um objeto ao `stories.json` com `id` único, `lv`, `kind` e `area`.
2. Cada pergunta tem de ter solução e `ajuda` com 2 a 4 passos. Nos problemas, a ajuda decompõe o problema como um adulto faria ao lado da criança: "Pega numa folha e escreve…", "Desenha…", "Primeiro soma a hora, depois os minutos…". Nunca dá a resposta final no último passo.
3. Nas perguntas `txt`, definir `conceitos` com muitos sinónimos (palavras de uma criança de 8 anos), `essencial` onde fizer falta, `minimo`, 2 ou 3 `exemplos` e uma `pista` por conceito. A pergunta pede de forma explícita tudo o que o corretor exige. Testar o corretor com respostas certas mal escritas, parciais e erradas.
4. Fazer uma ilustração SVG nova em `img/<id>.svg`, 640×400, no mesmo estilo das outras: formas planas, céu com gradiente, personagens com cara simples, cores vivas. Nas linhas abertas (`path` com `q`/`l`) usar sempre `fill="none"`.
5. Juntar casos de teste a `tests/casos.json` (certas, mal escritas, parciais e erradas) e correr os quatro testes de `tests/`. Testar localmente com `python3 -m http.server 8000`.

## Decisões já tomadas

- Primeiro foi feita uma ficha em Word para imprimir. Depois um artefacto no claude.ai (`https://claude.ai/artifact/VcxCvag9LdciWWafBfJ8CX`), que usava a capacidade de corrigir com o Claude. Depois uma versão Docker para a máquina Spaceship de casa (Windows, WSL2, SSH como `Emanuel`), que ficou por instalar porque a chave SSH não foi aceite. Por fim, o Emanuel escolheu o GitHub Pages: gratuito, sem servidor, abre em qualquer computador.
- Não há chamadas a APIs pagas nem modelos de IA. Tudo corre no browser.
- O repositório é público. As soluções estão visíveis no `stories.json`, o que é aceitável para este uso. Não pôr dados pessoais da criança no repositório.

## Como falar com o Emanuel

Em português de Portugal, direto, sem rodeios e sem travessões.
