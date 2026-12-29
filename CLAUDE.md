# Ler e pensar: contexto do projeto

## Objetivo

Regra do Emanuel (2026-12-22): tudo tem de ser simples para os pais e para as crianças. A criança só vê histórias, perguntas e estrelas. Na página dos pais fica em cima só o essencial; o resto vai para "Mais opções".

Aplicação web para o filho do Emanuel (3.º ano, Portugal) treinar a interpretação de textos e de problemas de matemática. A criança lê uma história ilustrada e responde a perguntas. Cada resposta é corrigida na hora, com pontos, estrelas, parabéns ou "tenta outra vez". Se não souber, pede ajuda passo a passo. O Emanuel quer acrescentar histórias com o Claude ao longo do tempo.

Todo o texto da aplicação é em português de Portugal (pequeno-almoço, autocarro, cromos, euros com vírgula: 0,75 €).

## Estado atual

O site está publicado no GitHub Pages desde 2026-12-20. Desde 2026-12-22 instala-se no ecrã principal, funciona sem internet e grava o progresso online no Supabase, com um código da família. Desde 2026-12-28 os pais entram com o email (código de 6 algarismos) e a criança responde sempre com frases completas. Tem 88 histórias: 28 de Português, 30 de Matemática e 30 de Estudo do Meio (10 por nível). As 20 histórias acrescentadas a 2026-12-20 foram escritas por agentes e revistas por uma professora de Português, um professor de Matemática, um revisor de ilustrações e dois validadores do corretor, que testaram mais de 400 respostas inventadas às cegas.

- Repositório público: `https://github.com/Eguerraa/lerepensar`, branch `main`.
- Site: `https://eguerraa.github.io/lerepensar/` (GitHub Pages, branch `main`, pasta `/`). Cada push para `main` publica de novo em cerca de um minuto.
- Os commits deste repositório usam o email noreply do GitHub (`git config user.email` local), para não expor o email de trabalho.
- Versão local para a rede de casa: `python3 -m http.server 8000 --bind 0.0.0.0` na pasta do projeto, depois `http://<IP do Mac>:8000/` noutro aparelho.

Respostas em frase completa (pedido do Emanuel, 2026-12-28, lote 5): para treinar a língua, todas as respostas escritas, em todas as disciplinas, têm de ser frases completas, com sujeito e verbo, maiúscula no início e ponto final ("A história aconteceu no sábado de manhã.", "A Maria comprou 24 cromos."). As opções de escolha múltipla passaram a frases completas, sem opção-armadilha (decisão do Emanuel: com armadilha a criança aprendia a escolher a mais comprida). Verdadeiro ou falso, `ordenar` e `ligar` ficaram como estavam. Processo: 4 escritores converteram 505 perguntas, uma professora de Português reviu a gramática, outra reviu as respostas que o corretor recusa como fragmento, e três validadores testaram respostas inventadas às cegas. Relatórios no scratchpad dessa sessão, pasta `frases5`.

Falta fazer:

1. Experimentar num aparelho real o que os simuladores não mostram: "Ouvir a história" com uma voz portuguesa e o gesto de deslizar do bordo para voltar (o botão voltar do Safari funciona). A 2026-12-22 a app foi testada no Safari dos simuladores do iPad (A16) e do iPhone 17, com iOS 27.3 em português: o teclado fica aberto depois de uma resposta errada e a caixa de resposta fica entre o painel do texto e o teclado (foi preciso corrigir, ver `campoVisivel`); o campo das horas abre o teclado com letras ("h" e ":" na segunda página); a instalação no ecrã principal, a cópia do progresso e a app sem internet funcionam. No iPhone, com o teclado aberto, a mensagem de "Ainda não" só aparece em parte, porque o painel do texto e o teclado ocupam quase todo o ecrã.

O 4.º lote (12 histórias, 2026-12-22) trouxe gramática em Português (nomes, adjetivos, verbos, sinónimos e antónimos, família de palavras, tipos de frase) e geometria em Matemática (figuras, simetria, perímetro, sólidos, faces e arestas, área em quadrículas), com os tipos de pergunta novos `ordenar` e `ligar`. Mesmo processo: 4 escritores, uma professora de Português, um professor de Matemática, um revisor de ilustrações (tirou das imagens de `simetria` e `arestas` o que dava respostas) e dois validadores do corretor (acerto às cegas de 84 % para 92 % em Português e de 80 % para 92 % em Matemática). Relatórios no scratchpad dessa sessão, pasta `novas4`.

O 3.º lote (15 histórias de Estudo do Meio, 2026-12-21: dentes, pele, roda dos alimentos, sono e exercício, primeiros socorros, habitats, animais domésticos, metamorfose, o inverno dos animais, o lince-ibérico, árvores, plantas que comemos, cortiça, o caminho da água na planta, algas) seguiu o mesmo processo. Os factos de saúde foram confirmados no SNS 24, na DGS e no INEM; os do lince no ICNF e na UICN; os da cortiça no Decreto-Lei 169/2001.

O 2.º lote (35 histórias, 2026-12-20) seguiu as Aprendizagens Essenciais do 3.º ano de março de 2026. Nos problemas, a ajuda segue as fases do livro PLIM! Aprendo a Resolver Problemas (o que sabes, o que te perguntam, escolhe uma estratégia, confirma), sem copiar enunciados. As páginas do livro não estão online.
2. Limpeza: a pasta antiga `~/Dev/ler-e-pensar` (versão Docker abandonada) tem uma chave SSH em `.deploy/` que já não é precisa. Perguntar ao Emanuel antes de apagar. Se a chave `claude-ler-e-pensar` chegou a ser autorizada na máquina Spaceship, deve ser retirada de lá.

## Ficheiros

- `index.html`: a aplicação inteira, num ficheiro só (HTML, CSS e JavaScript simples, sem build nem dependências). Fontes Baloo 2 e Nunito do Google Fonts.
- `stories.json`: histórias, perguntas, soluções, passos de ajuda e dados do corretor.
- `img/*.svg`: ilustrações estilo livro infantil, 640×400, uma por história, mais `capa.svg` para a página inicial.
- `tests/`: testes. `node tests/corretor.js` corre os casos de `tests/casos.json` (respostas de texto, número e horas, com a frase completa) e verifica que os `model` e `exemplos` passam no corretor. `node tests/leitores.js` testa a leitura de números e horas. `node tests/extenso.js` testa os números por extenso e a chamada de atenção. `python3 tests/estrutura.py` valida o `stories.json` e as imagens. `python3 tests/browser.py` (com o servidor local ligado e Playwright instalado) joga todas as histórias no browser com as respostas certas. `node tests/copia.js` testa a junção da cópia do progresso (também com ficheiros estragados ou com HTML). `python3 tests/treino.py` (com o servidor local ligado) testa o "Treinar o que falhei". `python3 tests/nuvem.py` (com o servidor local ligado) testa a gravação online com um Supabase simulado: dois browsers como dois aparelhos, código errado, falha de rede, dados online com HTML, desligar e apagar. `python3 tests/fichas.py` (com o servidor local ligado) testa as fichas para imprimir em todas as histórias e nas três formas de responder. `python3 tests/pwa.py` arranca o seu próprio servidor, verifica o manifest, os ícones, o service worker, guardar e recuperar uma cópia, e depois desliga o servidor e abre uma história de cada disciplina sem rede.
- `supabase/revisao.sql`: a tabela `lep_revisao` e a função `lep_contestar`, para as respostas que os pais marcam com "Estava certa".
- `.github/workflows/manter-supabase.yml`: de 3 em 3 dias faz uma leitura ao Supabase (com um código que não existe), para o projeto gratuito não pausar. Se falhar, o GitHub manda email. O GitHub desliga tarefas agendadas de repositórios públicos ao fim de 60 dias sem commits e avisa por email; volta-se a ligar em Actions.
- `tests/revisao.py` e `tests/avalia.js`: listam as respostas marcadas pelos pais e o que o corretor diz agora; `python3 tests/revisao.py aceite <ids>` (ou `recusada`) marca-as depois de revistas.
- `supabase/conta.sql`: a conta com email (tabela `lep_conta`, ligada a `auth.users`, e funções `lep_conta_ler`, `lep_conta_guardar`, `lep_conta_apagar`, só para sessões iniciadas). `tests/conta.py` (com o servidor local ligado) testa a entrada com email com um Supabase simulado: email e código errados, dois aparelhos, sessão renovada, sessão acabada, sair e apagar a conta.
- `supabase/config.toml` e `supabase/templates/codigo.html`: as definições da entrada com email e o email do código. O SMTP fica só no painel. Os comandos estão no topo do ficheiro.
- `supabase/progresso.sql`: a base de dados da gravação online (tabela `lep_progresso` e funções `lep_ler`, `lep_guardar`, `lep_apagar`). Pode correr-se outra vez sem estragar nada.
- `manifest.json`, `sw.js` e `icons/`: a app instalável. O `sw.js` guarda a app e todas as imagens para funcionar sem internet: o `index.html` e o `stories.json` vêm primeiro da rede (as histórias novas aparecem logo) e, sem rede ou com mais de 4 s de espera, do que está guardado; as imagens vêm do que está guardado e atualizam em segundo plano. Sempre que o `stories.json` chega da rede, guarda as imagens novas. Os ícones PNG são gerados a partir de `icons/icone.svg` (cantos redondos) e `icons/icone-cheio.svg` (ecrã inteiro, para o iPhone e para os ícones com máscara do Android). O service worker só corre em https ou em localhost: no IP da rede de casa a app funciona, mas sem modo offline.
- `README.md`: resumo para quem visitar o repositório.
- `.nojekyll`: para o GitHub Pages servir os ficheiros tal como estão.

## Como funciona a aplicação

- Menu inicial: título com o nome da criança (sempre com maiúscula em cada palavra, `maiusc`), uma frase e "Como funciona?" (as regras, em lista de frases curtas, para se ler no tablet), um cartão "Continua de onde ficaste" (história a meio, com "X de N perguntas feitas") ou "Próxima história de <disciplina>", três cartões de disciplina (Português, Matemática, Estudo do Meio) com as estrelas e o nível de cada uma, as últimas histórias feitas e, no topo ao lado das estrelas, o botão "Para os pais" (só na página inicial, pedido do Emanuel a 2026-12-28). Uma disciplina sem histórias aparece como "Em breve". As disciplinas estão em `AREAS` no `index.html`.
- Página da disciplina: histórias agrupadas por nível, estrelas por história, botão "Mudar de disciplina".
- Níveis: 1 Fácil, 2 Médio, 3 Difícil (campo `lv`), contados dentro de cada disciplina. Um nível abre quando todas as histórias do nível anterior, da mesma disciplina, têm pelo menos 2 estrelas. Ao desbloquear aparece, por exemplo: "Passaste o nível Fácil de Português! Agora vamos melhorar um bocadinho: o nível Médio está desbloqueado."
- História: o texto fica sempre legível enquanto a criança faz scroll nas perguntas (pedido do Emanuel). A imagem fica por cima, inteira, e sai com o scroll; o painel do texto fica preso e tem scroll próprio, com a última linha esbatida e a faixa "Continua ↓" quando há mais texto. O botão "Ver a imagem" abre a imagem inteira numa janela (para gráficos e relógios). Até 820 px de largura, o painel fica no topo e "Esconder o texto" encolhe-o. Ao responder, a página é redesenhada sem perder o sítio do texto, o foco volta ao campo se a resposta estiver errada (o teclado do telemóvel não fecha) e a página sobe só o necessário para se ver a mensagem.
- Cada pergunta tem um altifalante, "Ouvir a pergunta" (lê também as opções das de escolha). Quando a última pergunta fica respondida aparece "Respondeste a todas as perguntas!" e o resultado fica logo guardado, mesmo que a criança saia sem carregar em "Ver o resultado".
- Resultado: "Próxima história: <título>" (a seguinte da disciplina num nível aberto, primeiro as nunca feitas), "Repetir esta história" e "Escolher outra história".
- "Treinar o que falhei" (2026-12-22): cartão no menu, só quando há perguntas em que a criança errou ou pediu ajuda na última vez que fez cada história. Abre a história com o texto e só essas perguntas (história virtual `treino`, que não conta para as estrelas nem para os resultados), começando pela falha mais antiga. Acertar à primeira, sem ajuda, tira a pergunta do treino (`lep-treino` guarda quando); se voltar a falhar numa vez posterior, volta. No fim: "Acertaste à primeira X de N" e "Treinar mais".
- "Verdadeiro ou falso" escreve-se como `mc` com `"o": ["Verdadeiro", "Falso"]`.
- Histórias a meio: as respostas ficam guardadas e a história continua na primeira pergunta por responder; a página da disciplina mostra "A meio: 2 de 6".
- Página "Para os pais": no topo, "Guardar o progresso", que começa pela entrada com email; em "Mais opções", a conta (gravar agora, sair, apagar), o código da família (para quem não quer dar o email), como instalar a app e a cópia do progresso; depois, resumo por disciplina, perguntas em que a criança errou ou pediu ajuda (com as respostas tentadas e a certa) e as respostas escritas. Lê o `localStorage` deste browser.
- Fichas para imprimir (pedido do Emanuel, 2026-12-29): na página dos pais, "Escolher fichas" abre a página `fichas`. Os pais escolhem uma ou várias histórias, a forma de responder e se sai a imagem e a folha de soluções. "Misturado" é como no site; "Escolha múltipla" tem só cruzes, ordenar e ligar (as perguntas de número e horas ganham três opções geradas por `geraOpcoes`, as de texto saem); "Respostas escritas" tem só linhas (as de escolha passam a linhas, menos as que não se percebem sem as opções, `semOpcoes`; ordenar e ligar saem). Em Matemática há espaço para contas. Cada história começa numa folha nova. Imprime com `window.print()`: a folha está em `#papel`, que só aparece no `@media print` da página `fichas`. As fichas não contam para as estrelas e as escolhas não ficam guardadas.
- Cópia do progresso: "Guardar uma cópia" cria o ficheiro `ler-e-pensar-AAAA-MM-DD-HHhMM.json` com o nome, as estrelas e os resultados (as histórias a meio ficam de fora). No iPad e no iPhone abre o menu de partilhar (Guardar em Ficheiros, iCloud Drive, AirDrop, email); nos outros browsers descarrega o ficheiro. "Recuperar uma cópia" junta a cópia ao que está no aparelho sem apagar nada (`juntaCopia`): fica a melhor estrela de cada história, os resultados das duas sem repetidos (os 200 mais recentes) e o nome do aparelho. Os dados da cópia são limpos antes de entrar. A hora está no nome do ficheiro porque, só com a data, a segunda cópia do dia não ficava guardada nos Ficheiros do iPad.
- "Estava certa": na página dos pais, cada resposta errada numa pergunta de escrever (texto, número ou horas) tem o botão "Estava certa". Um toque e a pergunta passa a contar como certa, com os pontos dessa tentativa (2 à primeira, 1 à segunda, 0 depois, no máximo 1 com ajuda) e as estrelas refeitas; fica "certa (corrigida por ti)". A resposta segue para `lep_revisao` no Supabase, sem nome nem código (sem internet, espera em `lep-contestar`). A correção vai também na gravação online: ao juntar, um resultado repetido fica com a versão com mais pontos.
- Rever as respostas dos pais: `python3 tests/revisao.py`. Para cada uma, decidir se estava mesmo certa; se sim, acertar os `conceitos` (ou o leitor de números e horas), juntar o caso a `tests/casos.json` (ou `tests/leitores.js`), correr os testes e marcar `aceite`; se não, `recusada`.
- Entrar com email (pedido do Emanuel, 2026-12-28): na página dos pais, o pai ou a mãe escreve o email, recebe um código de 6 algarismos (Supabase Auth, sem palavra-passe, pedidos REST a `/auth/v1/otp`, `/verify` e `/token`, sem bibliotecas) e entra. O progresso fica na conta (`lep_conta`), com a mesma junção (`juntaCopia`) e as mesmas alturas de gravar da gravação com código. Ao entrar, o progresso de um código da família que estivesse ligado junta-se à conta, e o código deixa de ser usado nesse aparelho. A sessão renova-se sozinha; se acabar, a página pede para entrar outra vez e o progresso fica no aparelho. `lep-conta` guarda o email, a sessão, a última gravação e a última falha. Os emails saem pelo Gmail do Emanuel (SMTP próprio no Supabase, configurado por ele no painel; sem isso o Supabase só envia para a equipa do projeto, 2 por hora). Os modelos "Magic Link" e "Confirm signup", o endereço do site e os 6 algarismos do código estão em `supabase/config.toml` e `supabase/templates/codigo.html`, e aplicam-se com `supabase config push` (até 2026-12-29 estavam no projeto os valores de origem: email em inglês só com um link para `localhost:3000` e códigos de 8 algarismos). O envio foi configurado a 2026-12-28 e o primeiro email de teste chegou, mas foi para o spam: o remetente é um endereço @eguerrasolutions.pt enviado pelo Gmail, e o domínio não tem a assinatura DKIM do Google (só com Google Workspace). O Emanuel preferiu ficar assim; a app diz aos pais, em destaque, para procurarem o código na pasta Spam. Com `email:false` em `NUVEM`, a entrada com email desaparece e a página dos pais volta ao código da família; `tests/conta.py` liga-a no teste.
- Gravação online com código da família (Supabase, decisão do Emanuel a 2026-12-22; desde 2026-12-28 fica em "Mais opções"): na página dos pais, "Criar um código" gera o código da família (16 letras e algarismos sem 0, O, 1 e I, mostrado como `K7QM-9TXR-2WHC-PV4N`) e grava logo; noutro aparelho, "Já tenho um código" liga-o (um código que não existe online é recusado, para um erro de escrita não criar outro progresso). Depois, a app grava sozinha ao abrir, no fim de cada história, ao abrir a página dos pais e quando a internet volta (`sincroniza`): lê o que está online, junta com `juntaCopia` (a mesma da cópia em ficheiro) e grava a junção. Online fica o mesmo que na cópia em ficheiro: nome, estrelas e resultados com as respostas. Sem internet ou com o Supabase parado, a app funciona igual e a página dos pais diz desde quando não grava. Há "Gravar agora", "Copiar o código", "Desligar neste aparelho" (o progresso fica online) e "Apagar o progresso online". O endereço e a chave publicável estão em `NUVEM` no `index.html`; com `url` vazio, a gravação online desaparece da app.
- App instalada: no iPad e no iPhone, a app no ecrã principal tem o seu próprio armazenamento e começa vazia (confirmado no simulador); a cópia serve para passar o progresso do Safari para a app. No Safari do iPad e do iPhone, os dados de um site são apagados ao fim de 7 dias de uso do Safari sem o abrir; a app instalada não tem essa regra. "Guardar o progresso" está no topo da página dos pais porque, no simulador do iPad, com a página descida, o menu de partilhar abria fora do ecrã. Na app instalada, a app pede ao browser armazenamento persistente.
- O botão voltar do browser e o gesto de voltar do tablet andam entre história, disciplina e menu sem sair da aplicação (`pushState`/`popstate`).
- Cores: cada disciplina tem a sua cor (variáveis `--c`, `--c-txt`, `--c-btn` com `body[data-cor]`), com contraste WCAG AA nos temas claro e escuro. Uma pergunta falhada 3 vezes fica com moldura neutra e o valor errado riscado.
- A interface foi revista a 2026-12-20 por três agentes (experiência da criança e acessibilidade, aspeto visual, responsividade em 11 tamanhos de ecrã) e as propostas juntadas numa só versão. Relatórios no scratchpad dessa sessão.
- Pontos por pergunta: 2 à primeira tentativa, 1 à segunda, 0 depois. Com ajuda, no máximo 1 ponto. À terceira tentativa errada mostra a resposta certa (nas escritas, "Uma boa resposta seria: …"). As estrelas da história são `round(pontos / máximo × 3)`.
- "Preciso de ajuda": cada clique mostra mais um passo do campo `ajuda`.
- "Ouvir a história": `speechSynthesis` do browser, com voz pt-PT se existir. Lê frase a frase (`falar`): as falas compridas falham nos tablets. Se já estava a ler, pára e espera 150 ms antes de começar a leitura nova, porque no Safari do iPad uma fala pedida logo a seguir a `cancel()` acabava sem se ouvir (reproduzido no simulador do iPad a 2026-12-28; o Emanuel tinha dito que não funcionava nos tablets).
- Progresso e resultados ficam no `localStorage` do browser. `lep-v1` guarda o nome, as melhores estrelas (`best`), as respostas das histórias a meio (`ans`) e a última história aberta (`last`). `lep-resultados` guarda os últimos 200 resultados, com as respostas, tentativas, ajuda, as respostas tentadas (`tentadas`) e se acertou (`certa`). `lep-copia` guarda a data da última cópia feita neste aparelho. `lep-nuvem` guarda o código da família, a última gravação online e a última falha. Fora da gravação online (que é opcional), não há base de dados central.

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

Tipos de pergunta (todas têm `t`, `q` e `ajuda`, uma lista de passos). Desde 2026-12-28, as opções de escolha múltipla são frases completas, com maiúscula e ponto final ("A história aconteceu num sábado."), todas com a mesma forma e comprimento parecido; numa conta, "Faço a conta 4 × 6.". Verdadeiro ou falso continua `["Verdadeiro", "Falso"]`.

| `t` | Campos próprios | Correção |
|---|---|---|
| `mc` | `o` (opções), `a` (índice da certa) | escolha |
| `num` | `a` (número), `unit` | lê o número: "24", "24 cromos", "0,75", "3 500". Se a criança escrever a conta ("6 x 7 = 42", "24 = 4 x 6", "6 semanas são 42 dias"), lê o lado do "=" (ou "dá", "deu", "são", "fica") que não tem conta. Com `unit` em euros, aceita "1 euro e 55 cêntimos", "1€55", "1 e 55" e "155 cêntimos". Também lê por extenso ("três", "vinte e quatro", `numExtenso`), com ou sem algarismos na mesma frase |
| `hora` | `a` ("18:45") | aceita "18h45", "18:45", "18 e 45", "18h e 45", "18 horas e 45", "18 e meia", "meio-dia", "10 menos um quarto", "um quarto para as 10", e a conta "17h30 + 1h15 = 18h45". Se não perceber a hora, pede o formato sem contar tentativa |
| `ordenar` | `o` (3 a 6 frases, já pela ordem certa) | a app baralha-as (sempre da mesma maneira, nunca na ordem certa) e a criança toca nelas pela ordem; errada, diz quantas estavam no sítio certo e recomeça |
| `ligar` | `pares` (2 a 6 pares `[palavra, par]`) | para cada palavra, a criança escolhe entre todos os valores da direita e carrega em Verificar; errada, diz quantas estavam certas e limpa só as erradas |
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

Frase completa (2026-12-28): todas as perguntas `txt`, `num` e `hora` têm o campo `frase` e um `model` em frase completa (também as de número e horas: "A Maria comprou 24 cromos.", "O treino termina às 18h45.").

```json
"frase": {"comeco": "A Maria comprou", "verbos": ["comprou", "tem", "tinha", "ficou"], "sujeitos": ["Maria"]}
```

- `comeco`: o começo natural da resposta, com as palavras da pergunta, sem a resposta nem pistas dela. Aparece em "Começa assim: «A Maria comprou…»" e no último passo da ajuda, que a app junta sozinha (`passos`); não se escreve na `ajuda`.
- `verbos`: formas conjugadas que a criança pode usar (pelo menos 4, em vários tempos e com sinónimos; "é", "dá", "há" com acento; sem infinitivos). Servem para encontrar o verbo e para saber onde está o número da resposta. Deixar de fora um verbo que costuma vir antes de outro número do problema.
- `sujeitos` (opcional): palavras que podem ser o sujeito sem artigo ("comer" em "Comer doces dá cáries"). Nunca a unidade ou o complemento ("dias", "gramas"): deixavam passar "Esperaram 14 dias." sem sujeito.
- Nos `conceitos`, nenhuma palavra solta que esteja na pergunta ou no `comeco` (toda a resposta a teria). O `tests/estrutura.py` verifica.

## Frase completa (`fraseFalta`, `parteResposta` e `corrige` no `index.html`)

Pedido do Emanuel a 2026-12-28, para treinar a língua: a resposta escrita tem de ser uma frase completa, com sujeito e verbo, maiúscula no início e ponto final. Corre antes do conteúdo, só nas perguntas com `frase`. Por ordem:

1. Fragmento (da 1.ª vez pede para corrigir sem gastar tentativa e mostra "Começa assim: «…»"; da 2.ª conta como erro, `a.frag`): começa por "Porque", "Por que" ou "Que"; é só "Sim" ou "Não" (ou "Sim, porque…"); não tem verbo conjugado (infinitivos como "Para proteger do frio." não contam); ou não tem sujeito. O sujeito procura-se na oração principal (antes de "porque", "pois" ou "que", ou depois da vírgula de um começo como "Para saber,"): artigo e nome antes do verbo, um nome próprio, um pronome (ele, ela, eu; "nós" só com acento, "levaram-nos" não), uma das `sujeitos`, a 1.ª pessoa ("Somei…", "Devo…"), um número ou uma conta antes do verbo ("35 menos 29 dá 6."), ou o sujeito de outra oração coordenada ("Eram os caracóis e elas apanharam-nos."). Também contam como frases completas: a quantidade depois de verbos como sobrar, faltar, nascer, ficar, haver, ser no plural, com o verbo a concordar ("Sobram 6 rebuçados.", "Falta 1 euro.", "Foram para a panela 4 ingredientes."; "Saiu 4 dias depois." não); os impessoais ("Já não havia tempo.", "No inverno faz frio.", "É bom ajudar os amigos.", "Não se deve mentir."); as frases clivadas ("Foi o pai que comeu mais pizza."). Não contam "É um buraco.", "São afiados…", "Comprou 24 cromos.", "Vive com as pessoas.": falta o sujeito, mesmo que em português seja gramatical, porque o Emanuel pediu sujeito.
2. Maiúscula, ponto final (ou ! ? …) e nomes próprios da história com maiúscula (`nomesDe`: palavras com maiúscula a meio das frases da história que nunca aparecem em minúscula, tirando `NAO_NOME`): pede para corrigir, nunca gasta tentativa.
3. O conteúdo, como antes. Nas de número e horas (`parteResposta`): usa o que está antes de "porque"; se houver conta, o resultado; senão, o número a seguir a um dos `verbos`; conta também o último número da frase, se a oração dele não tiver outro verbo ("tinha 30 e deu 6, ficou com 24", "5 pintainhos e 4 cachorrinhos, 9 ao todo"), e o número antes de ", que são" ou ", ou seja". "Não tem", "nenhum" e "zero" valem 0. Nas horas, prefere o que vem a seguir a "às", e "da tarde" ou "da noite" somam 12 horas. Nas escritas, a semelhança com o `model` e os `exemplos` mede-se sem as palavras da pergunta e do começo, e uma palavra da pergunta só conta para um conceito se for igual (sem a tolerância a erros: "pode" não é "podre").

Números por extenso (pedido do Emanuel, 2026-12-29): "Nesta banda desenhada falam 3 personagens." está certa e tem os pontos todos, mas em Português e Estudo do Meio a mensagem chama a atenção: "Atenção: numa frase, escreve o número por extenso: «três personagens»." (`avisoNumero`). Só para a resposta das perguntas `num`, inteiros até 100; em Matemática, nas datas, nas horas e nos km/h ficam os algarismos. O `model` destas perguntas tem o número por extenso.

Construções erradas (pedido do Emanuel, 2026-12-29, `malConstruida`): "O caracol, fez que: ele sorriu e passeou." tinha sujeito, verbo e as ideias certas e passava. Agora "fez que…", "fez sorriu", "fez ele sorriu" e "que:" contam como fragmento (da 1.ª vez pede para corrigir, da 2.ª conta como erro), e a vírgula entre o sujeito e o verbo ("O caracol, sorriu…") pede para corrigir sem gastar tentativa. "Fez duas coisas: sorriu e passeou" e "fez que sim" estão certas. Quando aparecer outra construção errada, juntá-la aí com casos em `tests/casos.json`, certos e errados.

O corretor não verifica concordância, acentos nem ortografia (de propósito: a criança não falha por erros de ortografia). Os verbos reconhece-os por listas (`VERBOS`, `PRIMEIRA`) e por terminações (comprou, comeu, comem, sofreria): quando uma frase certa der "falta o verbo", juntar a forma à lista ou aos `verbos` da pergunta. `tests/limites.json` guarda frases completas que o corretor ainda recusa ("Tocou o sino da escola.", "Ser preguiçoso é mau.").

Acerto às cegas em 2026-12-28 (2236 respostas inventadas por três validadores sem verem os dados do corretor): 97,6 % na primeira medição (Português 97,1 %, Estudo do Meio 96,5 %, Matemática 98,4 %) e 99,6 % depois de afinar (99,8 %, 98,9 % e 99,9 %). O "depois" mede-se com as mesmas respostas que serviram para afinar, por isso é otimista.

## Corretor das respostas escritas (`gradeText` no `index.html`)

A decisão é sempre imediata, certo ou errado. O Emanuel recusou explicitamente as respostas "por corrigir mais tarde".

1. Normaliza o texto: minúsculas, sem acentos, "+" passa a "mais". As palavras são procuradas em duas versões da resposta: uma com as horas juntas ("1 hora e 15", "17h e 30", "17 e 30" passam a "1h15", "17h30") e outra sem essa junção e com as unidades coladas separadas ("1h" passa a "1 hora", "15min" a "15 minutos"), para não perder "1 hora" nem "15 minutos".
2. Se a resposta for quase igual à pergunta: errado ("Copiaste a pergunta…").
3. Para cada conceito, procura qualquer uma das `palavras`. Aceita erros de ortografia (distância de Levenshtein 1 em palavras com 5 a 7 letras, 2 em palavras com 8 ou mais), variações no fim da palavra (molhado, molhada, molhados) e expressões de várias palavras. "<" e ">" passam a "menor que" e "maior que". Palavras com 3 letras ou menos só contam se forem exatamente iguais. Números só contam se forem iguais ou tiverem a unidade colada ("15min", "18h45min", "200m" batem com "15", "18h45", "200"). Este último ponto foi um erro real: uma resposta certa do treino com "15min" deu errado.
4. Ideias erradas: se a resposta tiver uma expressão de `erros` (lista de `{"palavras": [...], "pista": "..."}`), é errado e aparece "Cuidado!" com a pista. Por exemplo "a cobra rasteja com as patas". Estas expressões aceitam erros de ortografia em cada palavra, e não contam se houver "não", "nunca", "nem" ou "jamais" nas 4 palavras antes ("não se deve pôr a cabeça para trás" está certo). Uma ideia errada que é ela própria negativa escreve-se com a negação dentro da expressão. Usar só expressões específicas da ideia errada, que não apareçam em respostas certas nem em negações.
5. Se faltar um conceito com `"essencial": true`: errado, com a pista desse conceito.
6. Certo e completo se encontrar pelo menos `minimo` conceitos, ou se a semelhança com o `model` ou os `exemplos` (Dice de trigramas) for de 0,62 ou mais.
7. Parcial se tiver os essenciais e pelo menos um conceito, sem chegar ao `minimo`. Conta como certa, com os pontos todos (decisão do Emanuel), e mostra "Está certo! Uma resposta completa seria assim: " seguido do `model`.
8. Caso contrário, errado, com a `pista` do primeiro conceito em falta ("Quase!" se encontrou algum conceito, "Ainda não." se não encontrou nenhum).

Regra para as perguntas escritas: se o corretor espera uma justificação, a pergunta tem de a pedir de forma explícita ("Explica porquê.", "Que conta fizeste e com que números?", "O que é e para que serve?"). Foi o erro corrigido em dezembro de 2026: a pergunta da Pipoca só perguntava o que a avó quis dizer e o corretor exigia que a criança dissesse que o Tomás ficou molhado. Marcar como `essencial` o conceito sem o qual a resposta está errada (quem, o quê). A justificação não é essencial. Se a pergunta tem duas partes igualmente válidas, nenhuma é essencial.

Casos testados: "o tomas tambem ficou todo molhdo" dá certo. "Que o Tomás também precisa de tomar banho" dá parcial. "que eles foram ao parque" dá errado, com a pista "Quem mais precisa de banho, além da Pipoca?". "a irmã porque comeu metade da pizza" dá errado (falta o pai, que é essencial).

## Histórias atuais

| Disciplina | Nível | id | Título |
|---|---|---|---|
| Português | 1 | pipoca | O Tomás e a Pipoca |
| Português | 1 | horta | A horta da avó Rosa |
| Português | 1 | convite | O convite da Leonor |
| Português | 1 | novelo | O Bolinhas e o novelo |
| Português | 1 | poema | A chuva |
| Português | 1 | bd | No recreio |
| Português | 1 | postal | Um postal das férias |
| Português | 1 | nomes | A Catarina vai a Lisboa |
| Português | 1 | sinonimos | O balão da Kiara |
| Português | 2 | golfinhos | Os golfinhos |
| Português | 2 | abelhas | As abelhas |
| Português | 2 | panquecas | A receita das panquecas |
| Português | 2 | apagao | A noite em que faltou a luz |
| Português | 2 | carta | Uma carta para o avô |
| Português | 2 | noticia | A feira do livro da escola |
| Português | 2 | avo | O meu avô |
| Português | 2 | galo | A lenda do galo de Barcelos |
| Português | 2 | macaca | O jogo da macaca |
| Português | 2 | adjetivos | A gata do cartaz |
| Português | 2 | familia | O sapato do Hugo |
| Português | 3 | amendoeiras | A lenda das amendoeiras |
| Português | 3 | tartaruga | A tartaruga que voltou ao mar |
| Português | 3 | cigarra | A cigarra e a formiga |
| Português | 3 | sopa | A sopa de pedra |
| Português | 3 | pastor | O pastor mentiroso |
| Português | 3 | diario | O diário da Madalena |
| Português | 3 | verbos | A raposa da peça de teatro |
| Português | 3 | frases | Um postal para o avô |
| Matemática | 1 | cromos | Os cromos da Maria |
| Matemática | 1 | macas | As maçãs do lanche |
| Matemática | 1 | mealheiro | O mealheiro do Rui |
| Matemática | 1 | ovos | Os ovos da quinta |
| Matemática | 1 | espetadas | As espetadas de fruta |
| Matemática | 1 | biblioteca | Os livros da biblioteca |
| Matemática | 1 | relogio | O relógio da sala |
| Matemática | 1 | figuras | O robô de papel da Raquel |
| Matemática | 1 | solidos | Os sólidos da Vera |
| Matemática | 2 | pizza | A pizza do jantar |
| Matemática | 2 | festa | A festa de anos |
| Matemática | 2 | calendario | As férias da Páscoa |
| Matemática | 2 | corrida | A corrida da escola |
| Matemática | 2 | sumos | O sabor preferido |
| Matemática | 2 | semanas | Sete dias, oito patas |
| Matemática | 2 | caminhada | A caminhada de um quilómetro |
| Matemática | 2 | colar | O colar de contas |
| Matemática | 2 | grafico | Os animais da quinta pedagógica |
| Matemática | 2 | simetria | A borboleta do Nuno |
| Matemática | 2 | arestas | Palitos e plasticina |
| Matemática | 3 | treino | O treino de futebol |
| Matemática | 3 | visita | A visita de estudo |
| Matemática | 3 | mercado | As compras no mercado |
| Matemática | 3 | canteiro | O canteiro da escola |
| Matemática | 3 | mochilas | O peso das mochilas |
| Matemática | 3 | chocolates | Os chocolates repartidos |
| Matemática | 3 | compras | A lista de compras com 40 euros |
| Matemática | 3 | azulejos | Os azulejos da parede |
| Matemática | 3 | perimetro | A fita dourada da Tânia |
| Matemática | 3 | quadriculas | O cercado das galinhas |
| Estudo do Meio | 1 | digestao | A viagem da sandes |
| Estudo do Meio | 1 | sentidos | Os cinco sentidos |
| Estudo do Meio | 1 | revestimento | Penas, pelos e escamas |
| Estudo do Meio | 1 | locomocao | Quem anda, quem voa, quem nada |
| Estudo do Meio | 1 | partes | As partes da planta |
| Estudo do Meio | 1 | dentes | Os dentes de leite |
| Estudo do Meio | 1 | pele | A pele que nos protege |
| Estudo do Meio | 1 | habitat | Onde vivem os animais? |
| Estudo do Meio | 1 | domesticos | Animais domésticos e selvagens |
| Estudo do Meio | 1 | arvores | As árvores do parque |
| Estudo do Meio | 2 | respirar | Ar para dentro, ar para fora |
| Estudo do Meio | 2 | coracao | O coração é uma bomba |
| Estudo do Meio | 2 | comer | O que comem os animais? |
| Estudo do Meio | 2 | feijao | O feijão que cresceu no algodão |
| Estudo do Meio | 2 | precisa | Do que precisa uma planta? |
| Estudo do Meio | 2 | alimentacao | A roda dos alimentos |
| Estudo do Meio | 2 | sono | Dormir e mexer |
| Estudo do Meio | 2 | metamorfose | Da lagarta à borboleta |
| Estudo do Meio | 2 | comemos | As plantas que comemos |
| Estudo do Meio | 2 | cortica | O sobreiro e a cortiça |
| Estudo do Meio | 3 | esqueleto | Ossos, músculos e uma queda |
| Estudo do Meio | 3 | nascer | Nascer de um ovo ou da barriga da mãe |
| Estudo do Meio | 3 | cadeia | Quem come quem? |
| Estudo do Meio | 3 | flor | Da flor ao fruto |
| Estudo do Meio | 3 | folhas | As folhas fabricam alimento |
| Estudo do Meio | 3 | socorros | Uma tarde de primeiros socorros |
| Estudo do Meio | 3 | inverno | Como passam o inverno os animais |
| Estudo do Meio | 3 | lince | O lince-ibérico |
| Estudo do Meio | 3 | aguaplanta | O caminho da água na planta |
| Estudo do Meio | 3 | algas | As algas da praia |

Os professores trocaram de nível `sumos` (para o 2) e `mercado` (para o 3) no 1.º lote, e `chocolates` (para o 3) e `grafico` (para o 2) no 2.º lote.

## Como acrescentar uma história

1. Juntar um objeto ao `stories.json` com `id` único, `lv`, `kind` e `area`.
2. Cada pergunta tem de ter solução e `ajuda` com 2 a 4 passos. As opções de escolha múltipla são frases completas. As perguntas `txt`, `num` e `hora` têm `frase` e `model` em frase completa (ver o esquema). Nos problemas, a ajuda decompõe o problema como um adulto faria ao lado da criança: "Pega numa folha e escreve…", "Desenha…", "Primeiro soma a hora, depois os minutos…". Nunca dá a resposta final no último passo.
3. Nas perguntas `txt`, definir `conceitos` com muitos sinónimos (palavras de uma criança de 8 anos), `essencial` onde fizer falta, `erros` para as ideias erradas mais prováveis, `minimo`, 2 ou 3 `exemplos` e uma `pista` por conceito. A pergunta pede de forma explícita tudo o que o corretor exige. Testar o corretor com respostas certas mal escritas, parciais e erradas.
4. Fazer uma ilustração SVG nova em `img/<id>.svg`, 640×400, no mesmo estilo das outras: formas planas, céu com gradiente, personagens com cara simples, cores vivas. Nas linhas abertas (`path` com `q`/`l`) usar sempre `fill="none"`.
5. Juntar casos de teste a `tests/casos.json` (certas em frase completa e em ordens diferentes, mal escritas, parciais, erradas, fragmentos e sem maiúscula ou ponto; esperado `certo`, `parcial`, `errado`, `fragmento` ou `pontuacao`, também nas de número e horas) e correr os quatro testes de `tests/`. Testar localmente com `python3 -m http.server 8000`.

## Decisões já tomadas

- Primeiro foi feita uma ficha em Word para imprimir. Depois um artefacto no claude.ai (`https://claude.ai/artifact/VcxCvag9LdciWWafBfJ8CX`), que usava a capacidade de corrigir com o Claude. Depois uma versão Docker para a máquina Spaceship de casa (Windows, WSL2, SSH como `Emanuel`), que ficou por instalar porque a chave SSH não foi aceite. Por fim, o Emanuel escolheu o GitHub Pages: gratuito, sem servidor, abre em qualquer computador.
- Não há chamadas a APIs pagas nem modelos de IA. Tudo corre no browser, menos a gravação online.
- Gravação online no Supabase (2026-12-22): o Emanuel escolheu "Guardar online" em vez de só avisos e cópias, para o progresso não se perder no Safari nem ao mudar de aparelho. Projeto `lerepensar`, ref `wibgxwnkinwhtxjyuwlp`, região West EU (Ireland), plano gratuito. Sem contas nem logins: quem tem o código da família lê e grava. A tabela tem RLS sem políticas e a chave publicável só chega às três funções `SECURITY DEFINER`; na base de dados fica o sha-256 do código, não o código. O verificador do Supabase (`supabase db advisors`) avisa que essas três funções são públicas: é de propósito. No plano gratuito, o Supabase pausa o projeto depois de cerca de uma semana sem uso e manda um email antes; os dados não se perdem e volta-se a ligar no painel. Online ficam o nome e as respostas da criança: usar só o primeiro nome.
- Para mexer na base de dados pela CLI: `supabase db query --remote=wibgxwnkinwhtxjyuwlp -f supabase/progresso.sql --yes --agent no` (a sessão da CLI chama-se `lerepensar-claude`). Sem `--agent no`, a CLI recusa perguntas quando corre dentro do Claude Code. O login precisa do Emanuel no browser e do código de verificação que lá aparece.
- O repositório é público. As soluções estão visíveis no `stories.json`, o que é aceitável para este uso. Não pôr dados pessoais da criança no repositório.

## Como falar com o Emanuel

Em português de Portugal, direto, sem rodeios e sem travessões.
