# Testa as fichas para imprimir: a página de escolha, as três formas de responder em todas as histórias, as opções geradas e o PDF.
# Uso: python3 -m http.server 8000 (noutra janela) e depois python3 tests/fichas.py [url] [pasta para guardar os PDF]
import json, os, re, sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
PASTA = sys.argv[2] if len(sys.argv) > 2 else None
st = json.load(open(os.path.join(os.path.dirname(__file__), "..", "stories.json")))
falhas, erros = 0, []
def ok(c, m):
    global falhas; falhas += not c; print("OK   " if c else "FALHA", m)
FOLHAS = """[...document.querySelectorAll('#papel .folha:not(.sol)')].map(f => ({titulo: f.querySelector('h2').textContent, img: !!f.querySelector('img'), texto: f.querySelectorAll('.tx p').length,
  per: [...f.querySelectorAll('.per')].map(p => ({q: p.querySelector('h3').textContent.replace(/^\\d+\\. /, ''), o: [...p.querySelectorAll('li span')].map(x => x.textContent), linhas: p.querySelectorAll('.linha').length, ligar: !!p.querySelector('.par2'), contas: !!p.querySelector('.contas')}))}))"""
SOL = "[...document.querySelectorAll('#papel .sol ol')].map(o => [...o.children].map(l => l.textContent))"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1000, "height": 900}); pg.on("pageerror", lambda x: erros.append(str(x)))
    pg.goto(URL, wait_until="networkidle"); pg.click("#pais"); pg.click("#fichas")
    ok(pg.is_disabled("#f-ok") and "pelo menos uma" in pg.inner_text("#f-n"), "sem histórias escolhidas não imprime")
    ok(pg.locator(".hs input").count() == len(st), "todas as histórias aparecem para escolher")
    pg.check('input[value="bd"]'); ok(pg.inner_text("#f-n") == "1 ficha, 6 perguntas", "conta as fichas: " + pg.inner_text("#f-n"))
    pg.evaluate("window.print = () => { window.imprimiu = 1 }"); pg.click("#f-ok"); pg.wait_for_function("window.imprimiu"); ok(True, "o botão abre a impressão")
    pg.uncheck('input[value="bd"]')
    pg.evaluate("document.querySelectorAll('.hs input').forEach(i => { i.checked = true; i.dispatchEvent(new Event('change', {bubbles: true})) })")
    for modo in ("misto", "escolha", "escrita"):
        pg.check(f'input[value="{modo}"]'); fs = pg.evaluate(FOLHAS); sol = pg.evaluate(SOL); por = {f["titulo"]: (f, sol[k]) for k, f in enumerate(fs)}; maus = []
        for s in st:
            f, r = por[s["title"]]; qs = {q["q"]: q for q in s["qs"]}
            if len(f["per"]) < 2 or len(f["per"]) != len(r) or f["texto"] != len(s["text"]): maus.append((s["id"], "perguntas ou soluções", len(f["per"]), len(r)))
            if modo == "misto" and len(f["per"]) != len(s["qs"]): maus.append((s["id"], "faltam perguntas"))
            for x, c in zip(f["per"], r):
                q = qs[x["q"]]; esc = bool(x["o"]) or x["ligar"]
                if esc == bool(x["linhas"]) or (modo == "escolha" and x["linhas"]) or (modo == "escrita" and esc): maus.append((s["id"], "forma", x))
                if modo == "misto" and (q["t"] in ("txt", "num", "hora")) != bool(x["linhas"]): maus.append((s["id"], "diferente do site", x))
                if x["o"] and q["t"] != "ordenar":
                    if c not in x["o"] or len(set(x["o"])) != len(x["o"]): maus.append((s["id"], "opções", x, c))
                    if q["t"] in ("num", "hora"):
                        if len(x["o"]) != 3 or not (c == q["model"] or c == f'{q["a"]} {q.get("unit", "")}'.strip()): maus.append((s["id"], "opções geradas", x, c))
                        if any(re.search(r"undefined|NaN|-\d", o) for o in x["o"]): maus.append((s["id"], "número estranho", x))
                        if PASTA: print("    ", s["id"], x["o"], "| certa:", c)
                if q["t"] == "mc" and c != q["o"][q["a"]]: maus.append((s["id"], "solução", c))
        ok(not maus, f"{modo}: {len(fs)} fichas, {sum(len(f['per']) for f in fs)} perguntas {maus[:3] if maus else ''}")
    pg.uncheck("#f-img"); pg.uncheck("#f-sol"); ok(pg.locator("#papel img").count() == 0 and pg.locator("#papel .sol").count() == 0, "sem imagem e sem soluções")
    pg.check("#f-img"); pg.check("#f-sol")
    pg.evaluate("document.querySelectorAll('.hs input').forEach(i => { i.checked = ['bd','pizza','nomes'].includes(i.value); i.dispatchEvent(new Event('change', {bubbles: true})) })")
    pg.emulate_media(media="print", color_scheme="dark"); ok(pg.is_visible("#papel") and not pg.is_visible("#app") and pg.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(255, 255, 255)", "na impressão só sai a ficha, em fundo branco")
    pg.emulate_media(media="null", color_scheme="light"); ok(not pg.is_visible("#papel"), "no ecrã a folha não aparece")
    for modo in ("misto", "escolha", "escrita"):
        pg.check(f'input[value="{modo}"]'); pdf = pg.pdf(prefer_css_page_size=True); n = len(re.findall(rb"/Type\s*/Page\b", pdf)); ok(4 <= n <= 12, f"PDF {modo}: {n} páginas para 3 fichas e as soluções")
        if PASTA: open(os.path.join(PASTA, f"ficha-{modo}.pdf"), "wb").write(pdf)
    if PASTA: pg.screenshot(path=os.path.join(PASTA, "fichas.png"), full_page=True)
    pg.go_back(); ok(pg.inner_text("#titulo") == "Para os pais" and pg.evaluate("document.querySelector('#papel').childElementCount") == 0, "voltar do browser vai para a página dos pais")
    b.close()
if erros: falhas += 1; print("Erros na página:", erros)
print(f"{falhas} falhas" if falhas else "TUDO OK"); sys.exit(1 if falhas else 0)
