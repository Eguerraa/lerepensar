# Ler e pensar: contexto do projeto

## Objetivo

Aplicação web para o filho do Emanuel (3.º ano, Portugal) treinar a interpretação de textos e de problemas de matemática. A criança lê uma história ilustrada e responde a perguntas. Cada resposta é corrigida na hora, com pontos, estrelas, parabéns ou "tenta outra vez". Se não souber, pede ajuda passo a passo. O Emanuel quer acrescentar histórias com o Claude ao longo do tempo.

Todo o texto da aplicação é em português de Portugal (pequeno-almoço, autocarro, cromos, euros com vírgula: 0,75 €).

## Estado atual

O site está publicado no GitHub Pages desde 2026-12-20 e foi confirmado num browser (6 histórias, todas as imagens, sem erros).

- Repositório público: `https://github.com/Eguerraa/lerepensar`, branch `main`.
- Site: `https://eguerraa.github.io/lerepensar/` (GitHub Pages, branch `main`, pasta `/`). Cada push para `main` publica de novo em cerca de um minuto.
- Os commits deste repositório usam o email noreply do GitHub (`git config user.email` local), para não expor o email de trabalho.
- Versão local para a rede de casa: `python3 -m http.server 8000 --bind 0.0.0.0` na pasta do projeto, depois `http://<IP do Mac>:8000/` noutro aparelho.

Falta fazer:

1. Limpeza: a pasta antiga `~/Dev/ler-e-pensar` (versão Docker abandonada) tem uma chave SSH em `.deploy/` que já não é precisa. Perguntar ao Emanuel antes de apagar. Se a chave `claude-ler-e-pensar` chegou a ser autorizada na máquina Spaceship, deve ser retirada de lá.

## Ficheiros

- `index.html`: a aplicação inteira, num ficheiro só (HTML, CSS e JavaScript simples, sem build nem dependências). Fontes Baloo 2 e Nunito do Google Fonts.
- `stories.json`: histórias, perguntas, soluções, passos de ajuda e dados do corretor.
- `img/*.svg`: ilustrações estilo livro infantil, 640×400, uma por história, mais `capa.svg` para a página inicial.
- `README.md`: resumo para quem visitar o repositório.
- `.nojekyll`: para o GitHub Pages servir os ficheiros tal como estão.

## Como funciona a aplicação

- Página inicial: nome da criança, histórias agrupadas por nível, estrelas por história, total de estrelas, últimas histórias feitas.
- Níveis: 1 Fácil, 2 Médio, 3 Difícil (campo `lv`). Um nível abre quando todas as histórias do nível anterior têm pelo menos 2 estrelas. Ao desbloquear aparece: "Passaste o nível Fácil! Agora vamos melhorar um bocadinho: o nível Médio está desbloqueado."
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
  "img": "cromos",
  "text": ["parágrafo 1", "parágrafo 2"],
  "qs": [ ...perguntas ]
}
```

`kind` é "Texto" ou "Problema". `img` é o nome do ficheiro em `img/` sem `.svg`.

Tipos de pergunta (todas têm `t`, `q` e `ajuda`, uma lista de passos):

| `t` | Campos próprios | Correção |
|---|---|---|
| `mc` | `o` (opções), `a` (índice da certa) | escolha |
| `num` | `a` (número), `unit` | extrai o número: "24", "24 cromos", "0,75" |
| `hora` | `a` ("18:45") | aceita "18h45", "18:45", "18 e 45" |
| `txt` | `model`, `conceitos`, `minimo`, `exemplos` | corretor local, ver abaixo |

Pergunta escrita:

```json
{
  "t": "txt",
  "q": "Explica por palavras tuas o que é o espiráculo.",
  "model": "É o buraco que os golfinhos têm no alto da cabeça e por onde respiram o ar.",
  "minimo": 2,
  "conceitos": [
    { "nome": "é um buraco", "palavras": ["buraco", "orificio", "furo", "nariz"], "pista": "O que é que os golfinhos têm no alto da cabeça?" },
    { "nome": "serve para respirar", "palavras": ["respira", "respirar", "ar"], "pista": "Para que serve esse buraco?" }
  ],
  "exemplos": ["É um buraco na cabeça por onde o golfinho respira"],
  "ajuda": ["passo 1", "passo 2"]
}
```

## Corretor das respostas escritas (`gradeText` no `index.html`)

A decisão é sempre imediata, certo ou errado. O Emanuel recusou explicitamente as respostas "por corrigir mais tarde".

1. Normaliza o texto: minúsculas, sem acentos, horas para o formato "18h30".
2. Se a resposta for quase igual à pergunta: errado ("Copiaste a pergunta…").
3. Para cada conceito, procura qualquer uma das `palavras`. Aceita erros de ortografia (distância de Levenshtein 1 em palavras com 5 a 7 letras, 2 em palavras com 8 ou mais), variações no fim da palavra (molhado, molhada, molhados) e expressões de várias palavras.
4. Certo se encontrar pelo menos `minimo` conceitos, ou se a semelhança com o `model` ou os `exemplos` (Dice de trigramas) for de 0,62 ou mais, ou de 0,45 ou mais com pelo menos um conceito.
5. Caso contrário, errado, com a `pista` do primeiro conceito em falta.

Casos testados: "o tomas tambem ficou todo molhdo" dá certo. "que eles foram ao parque" dá errado, com a pista "Quem mais precisa de banho, além da Pipoca?".

## Histórias atuais

| Nível | id | Título | Tipo |
|---|---|---|---|
| 1 | pipoca | O Tomás e a Pipoca | Texto |
| 1 | cromos | Os cromos da Maria | Problema |
| 2 | golfinhos | Os golfinhos | Texto |
| 2 | pizza | A pizza do jantar | Problema (frações) |
| 3 | treino | O treino de futebol | Problema (horas) |
| 3 | visita | A visita de estudo | Problema (vários passos) |

## Como acrescentar uma história

1. Juntar um objeto ao `stories.json` com `id` único, `lv` e `kind`.
2. Cada pergunta tem de ter solução e `ajuda` com 2 a 4 passos. Nos problemas, a ajuda decompõe o problema como um adulto faria ao lado da criança: "Pega numa folha e escreve…", "Desenha…", "Primeiro soma a hora, depois os minutos…". Nunca dá a resposta final no último passo.
3. Nas perguntas `txt`, definir `conceitos` com muitos sinónimos (palavras de uma criança de 8 anos), `minimo`, 2 ou 3 `exemplos` e uma `pista` por conceito. Testar o corretor com respostas certas mal escritas e com respostas erradas.
4. Fazer uma ilustração SVG nova em `img/<id>.svg`, 640×400, no mesmo estilo das outras: formas planas, céu com gradiente, personagens com cara simples, cores vivas. Nas linhas abertas (`path` com `q`/`l`) usar sempre `fill="none"`.
5. Testar localmente com `python3 -m http.server 8000`.

## Decisões já tomadas

- Primeiro foi feita uma ficha em Word para imprimir. Depois um artefacto no claude.ai (`https://claude.ai/artifact/VcxCvag9LdciWWafBfJ8CX`), que usava a capacidade de corrigir com o Claude. Depois uma versão Docker para a máquina Spaceship de casa (Windows, WSL2, SSH como `Emanuel`), que ficou por instalar porque a chave SSH não foi aceite. Por fim, o Emanuel escolheu o GitHub Pages: gratuito, sem servidor, abre em qualquer computador.
- Não há chamadas a APIs pagas nem modelos de IA. Tudo corre no browser.
- O repositório é público. As soluções estão visíveis no `stories.json`, o que é aceitável para este uso. Não pôr dados pessoais da criança no repositório.

## Como falar com o Emanuel

Em português de Portugal, direto, sem rodeios e sem travessões.
