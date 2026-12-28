# Ler e pensar

Jogo de leitura, problemas de matemática e estudo do meio para o 3.º ano. A criança escolhe a disciplina, lê uma história ilustrada, responde a perguntas de escolha múltipla, números, horas e respostas escritas, e recebe a correção na hora. Se não souber, o botão "Preciso de ajuda" mostra a resolução passo a passo.

É um site estático: funciona no GitHub Pages sem servidor. A gravação online usa o Supabase, só se os pais a ligarem.

## Como funciona

- `index.html`: a aplicação inteira (níveis, pontos, ajuda e corretor).
- `stories.json`: histórias, perguntas, soluções e passos de ajuda.
- `img/`: ilustrações de cada história.
- O progresso e os resultados ficam guardados no browser de cada computador. Na página "Para os pais" dá para guardar uma cópia do progresso num ficheiro e recuperá-la noutro aparelho.
- `manifest.json`, `sw.js` e `icons/`: a app pode ser instalada no ecrã principal e funciona sem internet.
- Respostas em frase completa: nas perguntas de escrever, a criança responde com sujeito e verbo, maiúscula e ponto final ("A Maria comprou 24 cromos."). A app diz o que falta sem gastar tentativa da primeira vez.
- Gravação online opcional no Supabase, com um código da família: o progresso junta-se em todos os aparelhos com o mesmo código. A base de dados está em `supabase/progresso.sql`. Entrar com email (código de 6 algarismos) está em `supabase/conta.sql`, ainda desligado.

## Níveis

Cada história tem uma disciplina (`area`: portugues, matematica ou estudo) e um `lv` (1 Fácil, 2 Médio, 3 Difícil). Dentro de cada disciplina, um nível abre quando todas as histórias do nível anterior têm pelo menos 2 estrelas.

## Tipos de pergunta em `stories.json`

| `t` | Campos | Correção |
|---|---|---|
| `mc` | `o` (opções), `a` (índice da certa) | escolha |
| `num` | `a` (número), `unit` | aceita "24", "24 cromos", "0,75", e a conta "6 x 7 = 42" |
| `hora` | `a` ("18:45") | aceita "18h45", "18:45", "18 e 45" |
| `txt` | `model`, `conceitos`, `minimo`, `exemplos` | ideias-chave com sinónimos e tolerância a erros; uma resposta parcial conta como certa |

Todas as perguntas têm `q` (pergunta) e `ajuda` (lista de passos).

## Publicar no GitHub Pages

1. Criar o repositório `lerepensar` no GitHub e fazer push desta pasta.
2. Em Settings, Pages: Source "Deploy from a branch", branch `main`, pasta `/ (root)`.
3. O site fica em `https://<utilizador>.github.io/lerepensar/`.

## Testar localmente

```
python3 -m http.server 8000
```

e abrir http://localhost:8000.

Testes: `node tests/corretor.js`, `node tests/leitores.js`, `node tests/copia.js`, `python3 tests/estrutura.py`, `python3 tests/browser.py`, `python3 tests/nuvem.py`, `python3 tests/conta.py`, `python3 tests/treino.py` e `python3 tests/pwa.py`.
