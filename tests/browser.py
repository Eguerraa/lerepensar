# Joga todas as histórias no browser, disciplina a disciplina, com as respostas certas, por ordem de nível.
# Uso: python3 -m http.server 8000 (noutra janela) e depois python3 tests/browser.py [url]
import json, os, sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
st = json.load(open(os.path.join(os.path.dirname(__file__), "..", "stories.json")))
falhas, erros = 0, []
def resposta(q):
    if "frase" in q: return q["model"]  # resposta em frase completa
    if q["t"] == "hora": return q["a"].replace(":", "h")
    if q["t"] == "num": return str(q["a"]).replace(".", ",") + " " + q.get("unit", "")
    return q["model"]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.on("pageerror", lambda x: erros.append(str(x)))
    pg.on("requestfailed", lambda r: "ABORTED" not in (r.failure or "") and erros.append("pedido falhou: " + r.url))  # ignora pedidos cancelados ao mudar de página
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(wait_until="networkidle")
    imgs = pg.eval_on_selector_all("img", "l => l.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.src)")
    if imgs: falhas += 1; print("ERRO imagens que não carregam no menu:", imgs)
    areas = [a for a in ("portugues", "matematica", "estudo") if any(s["area"] == a for s in st)]
    for a in areas:
        pg.goto(URL, wait_until="networkidle"); pg.click(f'[data-area="{a}"]')
        fechados = pg.eval_on_selector_all("[data-go][disabled]", "l => l.map(e => e.dataset.go)")
        esperado = [s["id"] for s in st if s["area"] == a and s["lv"] > 1]
        if sorted(fechados) != sorted(esperado): falhas += 1; print("ERRO níveis fechados no início em", a, ":", fechados)
        for s in sorted([s for s in st if s["area"] == a], key=lambda s: s["lv"]):
            pg.goto(URL, wait_until="networkidle"); pg.click(f'[data-area="{a}"]')
            if pg.is_disabled(f'[data-go="{s["id"]}"]'): falhas += 1; print("ERRO bloqueada:", s["id"]); continue
            pg.click(f'[data-go="{s["id"]}"]')
            for i, q in enumerate(s["qs"]):
                if q["t"] == "mc": pg.click(f'[data-q="{i}"][data-o="{q["a"]}"]'); continue
                if q["t"] in ("ordenar", "ligar"):
                    if q["t"] == "ordenar":
                        for k in range(len(q["o"])): pg.click(f'[data-ord="{i}:{k}"]')
                    else:
                        for r, par in enumerate(q["pares"]): pg.evaluate("([s, v]) => [...document.querySelectorAll(s)].find(b => b.dataset.v === v).click()", [f'[data-lig="{i}:{r}"]', par[1]])
                        pg.click(f'[data-ligok="{i}"]')
                    if pg.get_attribute(f"#q-{i}", "class").find("ok") < 0:
                        falhas += 1; print("ERRO", s["id"], f"q{i+1}", q["t"], "->", pg.inner_text(f"#m-{i}"))
                    continue
                sel = f'#in-{s["id"]}-{i}'; pg.fill(sel, resposta(q))
                if q["t"] == "txt": pg.click(f'[data-f="{i}"] button')
                else: pg.press(sel, "Enter")
                if pg.get_attribute(f"#q-{i}", "class").find("ok") < 0:
                    falhas += 1; print("ERRO", s["id"], f"q{i+1}", repr(resposta(q)), "->", pg.inner_text(f"#m-{i}"))
            pg.click("#fin")
            t = pg.inner_text("#dn")
            ok = "Acertaste tudo à primeira" in t
            falhas += not ok
            print("OK  " if ok else "ERRO", a, f"nível {s['lv']}", s["id"], "|", " ".join(t.split())[:100])
    b.close()
if erros: falhas += 1; print("Erros na página:", erros)
print("TUDO OK" if not falhas else f"{falhas} falhas"); sys.exit(1 if falhas else 0)
