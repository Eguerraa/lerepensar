# Testa "Treinar o que falhei": o cartão do menu, um treino com só as perguntas falhadas, o que sai do treino e o que fica,
# e que o treino não mexe nas estrelas nem nos resultados.
# Uso: python3 -m http.server 8000 (noutra janela) e depois python3 tests/treino.py [url]
import json, os, sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
st = json.load(open(os.path.join(os.path.dirname(__file__), "..", "stories.json")))
falhas, erros = 0, []
def ok(c, m):
    global falhas; falhas += not c; print("OK   " if c else "FALHA", m)
def resposta(q):
    if "frase" in q: return q["model"]  # resposta em frase completa
    if q["t"] == "hora": return q["a"].replace(":", "h")
    if q["t"] == "num": return str(q["a"]).replace(".", ",") + " " + q.get("unit", "")
    return q["model"]
def responde(pg, i, q, certa=True):
    if q["t"] == "mc":
        k = q["a"] if certa else (q["a"] + 1) % len(q["o"]); pg.click(f'[data-q="{i}"][data-o="{k}"]'); return
    if q["t"] == "ordenar":
        ordem = range(len(q["o"])) if certa else [1, 0] + list(range(2, len(q["o"])))
        for k in ordem: pg.click(f'[data-ord="{i}:{k}"]')
        return
    if q["t"] == "ligar":
        for r, par in enumerate(q["pares"]):
            v = par[1] if certa or r else [p[1] for p in q["pares"] if p[1] != par[1]][0]
            pg.evaluate("([s, v]) => [...document.querySelectorAll(s)].find(b => b.dataset.v === v).click()", [f'[data-lig="{i}:{r}"]', v])
        pg.click(f'[data-ligok="{i}"]'); return
    sel = f'#in-_treino-{i}'; pg.fill(sel, resposta(q) if certa else (("Eu não sei a resposta." if q["t"] == "txt" else "A resposta é 999.") if "frase" in q else "não sei" if q["t"] == "txt" else "1"))
    if q["t"] == "txt":
        if not certa: pg.fill(sel, "Eu não sei bem isto." if "frase" in q else "não sei bem isto")
        pg.click(f'[data-f="{i}"] button')
    else: pg.press(sel, "Enter")
a, b2 = [s for s in st if s["area"] == "matematica" and s["lv"] == 1][:2]
def linha(s, quando, falhadas, ajuda=()):
    return {"historia": s["id"], "titulo": s["title"], "disciplina": s["area"], "nivel": 1, "nome": "", "max": len(s["qs"]) * 2, "quando": quando, "estrelas": 2,
            "pontos": sum(0 if i in falhadas else 1 if i in ajuda else 2 for i in range(len(s["qs"]))),
            "respostas": [{"pergunta": q["q"], "resposta": "x", "tentadas": ["x"], "certa": i not in falhadas, "tentativas": 1,
                           "pontos": 0 if i in falhadas else 1 if i in ajuda else 2, "ajuda": 1 if i in ajuda else 0, "esperado": ""} for i, q in enumerate(s["qs"])]}
with sync_playwright() as p:
    br = p.chromium.launch(); c = br.new_context(service_workers="block"); pg = c.new_page()
    pg.on("pageerror", lambda x: erros.append(str(x)))
    pg.goto(URL, wait_until="networkidle"); pg.evaluate("localStorage.clear()"); pg.reload(wait_until="networkidle")
    ok(not pg.is_visible("#treinar"), "sem resultados, não há cartão de treino")
    # a: falhou as perguntas 0 e 2 numa vez antiga, mas a última vez só falhou a 2 e pediu ajuda na 1; b2: falhou a 0
    res = [linha(a, 1000, {0, 2}), linha(a, 3000, {2}, ajuda={1}), linha(b2, 2000, {0})]
    pg.evaluate("r => { localStorage.setItem('lep-resultados', JSON.stringify(r)); localStorage.setItem('lep-v1', JSON.stringify({name: '', best: {}, ans: {}})) }", res)
    pg.reload(wait_until="networkidle")
    ok(pg.is_visible("#treinar") and "3 perguntas para treinar" in pg.inner_text("#treinar"), "cartão: " + " ".join(pg.inner_text("#treinar").split()))
    ok(b2["title"] in pg.inner_text("#treinar"), "começa pela falha mais antiga (" + b2["id"] + ")")
    estrelas = pg.inner_text("#tot")
    pg.click("#treinar")
    ok(pg.locator(".q").count() == 1 and b2["qs"][0]["q"] in pg.inner_text("#q-0"), "o treino só mostra a pergunta falhada")
    ok(pg.is_visible(".reader .txt") and b2["text"][0][:30] in pg.inner_text(".reader .txt"), "com o texto da história à vista")
    responde(pg, 0, b2["qs"][0]); pg.click("#fin")
    ok("Acertaste à primeira 1 de 1" in pg.inner_text("#dn") and pg.is_visible("#mais"), "fim do treino: " + " ".join(pg.inner_text("#dn").split())[:90])
    pg.click("#mais")
    ok(pg.locator(".q").count() == 2, "treinar mais: as 2 perguntas de " + a["id"] + " (a falhada e a da ajuda)")
    responde(pg, 0, a["qs"][1])               # certa à primeira
    responde(pg, 1, a["qs"][2], certa=False)  # errada
    responde(pg, 1, a["qs"][2])               # certa à segunda: fica no treino
    pg.click("#fin")
    ok("1 de 2" in pg.inner_text("#dn") and pg.is_visible("#mais"), "uma ficou para o próximo treino")
    pg.click("#home")
    ok("1 pergunta para treinar" in pg.inner_text("#treinar"), "o cartão agora diz 1 pergunta")
    ok(pg.inner_text("#tot") == estrelas and len(pg.evaluate("JSON.parse(localStorage.getItem('lep-resultados'))")) == 3, "o treino não mexe nas estrelas nem nos resultados")
    # fazer outra vez a história e falhar a mesma pergunta: volta ao treino
    pg.evaluate("r => { const l = JSON.parse(localStorage.getItem('lep-resultados')); l.push(r); localStorage.setItem('lep-resultados', JSON.stringify(l)) }", linha(b2, 9e12, {0}))
    pg.reload(wait_until="networkidle")
    ok("2 perguntas para treinar" in pg.inner_text("#treinar"), "falhar outra vez uma pergunta já treinada volta a pô-la no treino")
    pg.click("#treinar"); pg.click("#back"); pg.reload(wait_until="networkidle")
    ok(pg.is_visible("#treinar") and not pg.is_visible("#cont") or "Continua" not in (pg.inner_text("#cont") if pg.is_visible("#cont") else ""), "sair a meio do treino não cria um 'Continua de onde ficaste'")
    br.close()
if erros: falhas += 1; print("Erros na página:", erros)
print("TUDO OK" if not falhas else f"{falhas} falhas"); sys.exit(1 if falhas else 0)
