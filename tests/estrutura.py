# Valida o stories.json e as ilustrações. Uso: python3 tests/estrutura.py
import unicodedata, json, os, re, subprocess, sys
raiz = os.path.join(os.path.dirname(__file__), "..")
st = json.load(open(os.path.join(raiz, "stories.json")))
erros = []
def e(m): erros.append(m)
ids = [s["id"] for s in st]
if len(ids) != len(set(ids)): e("ids repetidos")
for s in st:
    i = s["id"]
    for k in ("id", "lv", "title", "kind", "area", "img", "text", "qs"):
        if k not in s: e(f"{i}: falta {k}")
    if s.get("kind") not in ("Texto", "Problema", "Estudo do Meio"): e(f"{i}: kind inválido")
    if s.get("area") not in ("portugues", "matematica", "estudo"): e(f"{i}: area inválida (portugues, matematica ou estudo)")
    if s.get("lv") not in (1, 2, 3): e(f"{i}: lv inválido")
    if not os.path.exists(os.path.join(raiz, "img", s.get("img", "") + ".svg")): e(f"{i}: falta img/{s.get('img')}.svg")
    tudo = " ".join(s["text"]) + " " + json.dumps(s["qs"], ensure_ascii=False)
    if "—" in tudo: e(f"{i}: tem travessão")
    for n, q in enumerate(s["qs"], 1):
        w = f"{i} q{n}"
        if not q.get("q"): e(f"{w}: sem pergunta")
        aj = q.get("ajuda", [])
        if not 2 <= len(aj) <= 4: e(f"{w}: ajuda com {len(aj)} passos")
        t = q.get("t")
        if t == "mc":
            if not (isinstance(q.get("a"), int) and 0 <= q["a"] < len(q.get("o", []))): e(f"{w}: índice da certa inválido")
            if len(set(q.get("o", []))) != len(q.get("o", [])): e(f"{w}: opções repetidas")
        elif t == "num":
            if not isinstance(q.get("a"), (int, float)): e(f"{w}: resposta num inválida")
        elif t == "hora":
            if not re.fullmatch(r"\d{1,2}:\d{2}", str(q.get("a"))): e(f"{w}: hora inválida")
        elif t == "ordenar":
            o = q.get("o", [])
            if not (3 <= len(o) <= 6 and all(isinstance(x, str) and x for x in o)) or len(set(o)) != len(o): e(f"{w}: ordenar precisa de 3 a 6 frases diferentes em o")
        elif t == "ligar":
            pr = q.get("pares", [])
            if not 2 <= len(pr) <= 6 or any(not (isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) and y for y in x)) for x in pr): e(f"{w}: ligar precisa de 2 a 6 pares [palavra, par]")
            elif len({x[0] for x in pr}) != len(pr) or len({x[1] for x in pr}) < 2: e(f"{w}: ligar com palavras repetidas ou com uma só opção")
        elif t == "txt":
            for k in ("model", "conceitos", "minimo", "exemplos"):
                if k not in q: e(f"{w}: falta {k}")
            if q.get("minimo", 0) > len(q.get("conceitos", [])): e(f"{w}: minimo maior do que os conceitos")
            for c in q.get("conceitos", []):
                if not c.get("palavras") or not c.get("pista"): e(f"{w}: conceito sem palavras ou pista")
                if "essencial" in c and not isinstance(c["essencial"], bool): e(f"{w}: essencial não é true/false")
            for x in q.get("erros", []):
                if not x.get("palavras") or not x.get("pista"): e(f"{w}: erro sem palavras ou pista")
        else: e(f"{w}: tipo {t} desconhecido")
        # frase completa (2026-12-28): começo, verbos, e o modelo em frase
        fr = q.get("frase")
        if fr is not None:
            if t not in ("txt", "num", "hora"): e(f"{w}: frase só nas perguntas de escrever")
            if not (isinstance(fr.get("comeco"), str) and fr["comeco"].strip()): e(f"{w}: frase sem comeco")
            if not (isinstance(fr.get("verbos"), list) and fr["verbos"] and all(isinstance(x, str) and x for x in fr["verbos"])): e(f"{w}: frase sem verbos")
            if "sujeitos" in fr and not (isinstance(fr["sujeitos"], list) and all(isinstance(x, str) and x for x in fr["sujeitos"])): e(f"{w}: sujeitos inválidos")
            if set(fr) - {"comeco", "verbos", "sujeitos"}: e(f"{w}: frase com campos desconhecidos")
            frases = [q.get("model", "")] + q.get("exemplos", [])
            if not q.get("model"): e(f"{w}: com frase precisa de model")
            for x in frases:
                if x and not (x[0].isupper() and re.search(r"[.!?]$", x)): e(f"{w}: modelo ou exemplo sem maiúscula ou ponto: {x}")
            # uma palavra de um conceito que está na pergunta ou no começo aparece em todas as respostas
            daq = set(re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", (q["q"] + " " + fr.get("comeco", "")).lower()).encode("ascii", "ignore").decode()).split())
            for c in q.get("conceitos", []):
                for pal in c.get("palavras", []):
                    if " " not in pal.strip() and pal.strip() in daq: e(f"{w}: a palavra «{pal}» do conceito «{c.get('nome')}» está na pergunta ou no começo")
        elif t in ("num", "hora") and "model" in q: e(f"{w}: model sem frase")
    if s["qs"] and s["qs"][-1]["t"] != "txt" and s["id"] not in ("cromos",): e(f"{i}: não acaba numa pergunta escrita")
for f in sorted(os.listdir(os.path.join(raiz, "img"))):
    p = os.path.join(raiz, "img", f)
    if subprocess.run(["xmllint", "--noout", p], capture_output=True).returncode: e(f"{f}: SVG inválido")
    svg = open(p).read()
    if 'viewBox="0 0 640 400"' not in svg: e(f"{f}: viewBox diferente de 0 0 640 400")
    if re.search(r"<script|href=\"http", svg): e(f"{f}: script ou referência externa")
# app instalável: os ficheiros que o sw.js guarda e os ícones do manifest.json têm de existir (senão o service worker não instala)
sw = open(os.path.join(raiz, "sw.js")).read()
base = re.search(r"const BASE = \[(.*?)\];", sw, re.S)
if not base: e("sw.js: não encontrei a lista BASE")
else:
    for f in re.findall(r"'([^']+)'", base.group(1)):
        if f != "./" and not os.path.exists(os.path.join(raiz, f)): e(f"sw.js: falta {f}")
man = json.load(open(os.path.join(raiz, "manifest.json")))
for ic in man.get("icons", []):
    if not os.path.exists(os.path.join(raiz, ic["src"])): e(f"manifest.json: falta {ic['src']}")
for k in ("name", "short_name", "start_url", "display", "icons"):
    if k not in man: e(f"manifest.json: falta {k}")
print("\n".join(erros) or f"OK: {len(st)} histórias e {len(os.listdir(os.path.join(raiz, 'img')))} imagens")
sys.exit(1 if erros else 0)
