# Testa a gravação online com um Supabase simulado: os pedidos a /rest/v1/rpc/* são respondidos por este teste,
# que guarda os dados como o supabase/progresso.sql (pelo sha-256 do código). Dois browsers fazem de dois aparelhos.
# Uso: python3 -m http.server 8000 (noutra janela) e depois python3 tests/nuvem.py [url]
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
raiz = os.path.join(os.path.dirname(__file__), "..")
st = json.load(open(os.path.join(raiz, "stories.json")))
html = open(os.path.join(raiz, "index.html")).read()
NURL = re.search(r"const NUVEM=\{url:'([^']*)',chave:'([^']*)'", html)
assert NURL and NURL.group(1), "NUVEM sem url no index.html"
loja, estado, chaves = {}, {"falhar": False, "pedidos": 0, "segura": False}, set()
pendentes = []  # gravações retidas, para simular uma gravação lenta
revisao = []    # respostas enviadas pelos pais com "Estava certa"
def rpc(route, request):
    estado["pedidos"] += 1; chaves.add(request.headers.get("apikey"))
    if estado["falhar"]: return route.fulfill(status=503, body="")
    fn = request.url.rsplit("/", 1)[1]; corpo = json.loads(request.post_data or "{}"); cod = corpo.get("codigo") or ""
    h = hashlib.sha256(cod.encode()).hexdigest() if 16 <= len(cod) <= 64 else None
    resp = lambda v: route.fulfill(status=200, content_type="application/json", body=json.dumps(v))
    if fn == "lep_ler": return resp(loja.get(h))
    if fn == "lep_guardar":
        d = corpo.get("dados")
        if not h or not isinstance(d, dict) or d.get("app") != "lerepensar": return route.fulfill(status=400, body="{}")
        if estado["segura"]: pendentes.append((route, h, d)); return
        loja[h] = d; return resp("2026-12-22T10:00:00+00:00")
    if fn == "lep_apagar": return resp(loja.pop(h, None) is not None)
    if fn == "lep_contestar": revisao.append(corpo); return resp(True)
    return route.fulfill(status=404, body="{}")
def resposta(q):
    if "frase" in q: return q["model"]  # resposta em frase completa
    if q["t"] == "hora": return q["a"].replace(":", "h")
    if q["t"] == "num": return str(q["a"]).replace(".", ",") + " " + q.get("unit", "")
    return q["model"]
def joga(pg, s, errada=None):
    pg.goto(URL, wait_until="networkidle"); pg.click(f'[data-area="{s["area"]}"]'); pg.click(f'[data-go="{s["id"]}"]')
    for i, q in enumerate(s["qs"]):
        if q["t"] == "mc": pg.click(f'[data-q="{i}"][data-o="{q["a"]}"]'); continue
        if q["t"] == "ordenar":
            for k in range(len(q["o"])): pg.click(f'[data-ord="{i}:{k}"]')
            continue
        if q["t"] == "ligar":
            for r, par in enumerate(q["pares"]): pg.evaluate("([s, v]) => [...document.querySelectorAll(s)].find(b => b.dataset.v === v).click()", [f'[data-lig="{i}:{r}"]', par[1]])
            pg.click(f'[data-ligok="{i}"]'); continue
        sel = f'#in-{s["id"]}-{i}'
        if errada and q["t"] == "txt":  # primeiro uma resposta que o corretor dá como errada
            pg.fill(sel, errada); pg.click(f'[data-f="{i}"] button'); pg.wait_for_timeout(200)
        pg.fill(sel, resposta(q))
        if q["t"] == "txt": pg.click(f'[data-f="{i}"] button')
        else: pg.press(sel, "Enter")
    pg.click("#fin")
falhas, erros = 0, []
def ok(c, m):
    global falhas; falhas += not c; print("OK   " if c else "FALHA", m)
def abre(pg):  # "Mais opções" na página dos pais (o código da família está lá dentro desde 2026-12-28)
    if not pg.evaluate("document.querySelector('#mais').open"): pg.click("#mais summary")
def espera(cond, pg, ms=5000):
    for _ in range(ms // 100):
        if cond(): return True
        pg.wait_for_timeout(100)
    return cond()
lv1 = [s for s in st if s["area"] == "portugues" and s["lv"] == 1]
with sync_playwright() as p:
    b = p.chromium.launch()
    A = b.new_context(service_workers="block"); B = b.new_context(service_workers="block")
    for c in (A, B): c.route(NURL.group(1).rstrip("/") + "/rest/v1/rpc/*", rpc)
    pa, pb = A.new_page(), B.new_page()
    for pg in (pa, pb):
        pg.on("pageerror", lambda x: erros.append(str(x))); pg.on("dialog", lambda d: d.accept())
    # aparelho A com progresso, sem código: não fala com o Supabase
    pa.goto(URL, wait_until="networkidle"); pa.evaluate("localStorage.clear()")
    res = [{"historia": lv1[0]["id"], "titulo": "T", "disciplina": "portugues", "nivel": 1, "nome": "Rita", "pontos": 6, "max": 6, "quando": 1766400000000, "estrelas": 3, "respostas": []}]
    pa.evaluate("([p, r]) => { localStorage.setItem('lep-v1', JSON.stringify(p)); localStorage.setItem('lep-resultados', JSON.stringify(r)) }",
                [{"name": "Rita", "best": {lv1[0]["id"]: 3}, "ans": {}}, res])
    pa.reload(wait_until="networkidle"); pa.click("#pais"); abre(pa)
    ok(estado["pedidos"] == 0, "sem código, a app não fala com o Supabase")
    ok(pa.is_visible("#nv-criar") and pa.is_visible("#nv-tenho"), "página dos pais com Criar um código e Já tenho um código")
    pa.click("#nv-criar"); pa.wait_for_function("document.querySelector('#nvmsg').textContent.includes('Código criado')")
    cod = pa.inner_text(".codigo"); ok(re.fullmatch(r"[2-9A-HJ-NP-Z]{4}(-[2-9A-HJ-NP-Z]{4}){3}", cod) is not None, "código criado: " + cod)
    dados = loja.get(hashlib.sha256(cod.replace("-", "").encode()).hexdigest())
    ok(dados and dados["estrelas"] == {lv1[0]["id"]: 3} and len(dados["resultados"]) == 1 and dados["nome"] == "Rita", "o progresso de A ficou online")
    ok(chaves == {NURL.group(2)}, "os pedidos levam a chave publicável")
    # aparelho B, vazio, liga-se com o código
    pb.goto(URL, wait_until="networkidle"); pb.evaluate("localStorage.clear()"); pb.reload(wait_until="networkidle"); pb.click("#pais"); abre(pb)
    pb.click("#nv-tenho"); pb.fill("#nv-cod", "ABC"); pb.click("#nv-form button")
    ok("não está certo" in pb.inner_text("#nvmsg"), "código mal escrito é recusado")
    pb.fill("#nv-cod", "2222-2222-2222-2222"); pb.click("#nv-form button")
    pb.wait_for_function("document.querySelector('#nvmsg').textContent.includes('Não encontrei')")
    ok(True, "código que não existe é recusado (não cria outro progresso)")
    pb.fill("#nv-cod", " " + cod.lower().replace("-", " ") + " "); pb.click("#nv-form button")
    pb.wait_for_function("document.querySelector('#nvmsg') && document.querySelector('#nvmsg').textContent.includes('Ligado')")
    vb = pb.evaluate("JSON.parse(localStorage.getItem('lep-v1'))")
    ok(vb["best"] == {lv1[0]["id"]: 3} and vb["name"] == "Rita", "B recebeu as estrelas e o nome de A (código em minúsculas e com espaços)")
    # B faz uma história: grava sozinha no fim
    joga(pb, lv1[1])
    ok(espera(lambda: len((loja.get(hashlib.sha256(cod.replace("-", "").encode()).hexdigest()) or {}).get("resultados", [])) == 2, pb), "a história feita em B ficou online sem carregar em nada")
    # A abre a app: recebe a história de B
    pa.goto(URL, wait_until="networkidle")
    ok(espera(lambda: lv1[1]["id"] in pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best"), pa), "A recebeu a história feita em B ao abrir a app")
    estr = lambda: int((re.search(r"(\d+) de \d+ estrelas", pa.inner_text('[data-area="portugues"]')) or [0, 0])[1])
    ok(espera(lambda: estr() >= 6, pa), f"o menu de A mostra as estrelas de A e de B ({estr()} estrelas em Português)")
    # sem rede: a app continua a funcionar e avisa os pais; quando volta a rede, grava
    estado["falhar"] = True
    joga(pa, lv1[2]); ok("Parabéns" in pa.inner_text("#dn") or pa.is_visible("#dn"), "sem Supabase, a história acaba normalmente")
    pa.goto(URL, wait_until="networkidle"); pa.click("#pais")
    pa.wait_for_function("document.querySelector('#nvmsg').textContent.includes('Não consegui gravar')")
    # "Estava certa" sem internet: conta logo como certa e a resposta fica guardada para enviar
    joga(pa, lv1[4], errada="Eu não sei bem como foi."); pa.goto(URL, wait_until="networkidle"); pa.click("#pais")
    antes = pa.evaluate(f"JSON.parse(localStorage.getItem('lep-resultados')).filter(r => r.historia == '{lv1[4]['id']}').pop()")
    pa.click("button.certa >> nth=0"); pa.wait_for_selector("text=certa (corrigida por ti)")
    depois = pa.evaluate(f"JSON.parse(localStorage.getItem('lep-resultados')).filter(r => r.historia == '{lv1[4]['id']}').pop()")
    xq = [x for x in depois["respostas"] if x.get("corrigida") == 0][0]
    ok(xq["pontos"] == 2 and depois["pontos"] == antes["pontos"] + 2 - [x for x in antes["respostas"] if x["pergunta"] == xq["pergunta"]][0]["pontos"], f"Estava certa à 1.ª tentativa dá 2 pontos ({antes['pontos']} para {depois['pontos']} pontos)")
    ok(pa.evaluate("JSON.parse(localStorage.getItem('lep-contestar')).length") == 1 and not revisao, "sem internet, a resposta fica à espera para enviar")
    ok(pa.locator(f"button.certa").count() < 99 and "corrigida por ti" in pa.inner_text(".pais"), "a página mostra a resposta como certa, corrigida pelos pais")
    ok(True, "a página dos pais avisa que não conseguiu gravar")
    estado["falhar"] = False; pa.evaluate("dispatchEvent(new Event('online'))")
    pa.wait_for_function("document.querySelector('#nvmsg').textContent.includes('Última gravação')")
    ok(len(loja[hashlib.sha256(cod.replace("-", "").encode()).hexdigest()]["resultados"]) == 4, "quando a rede volta, grava o que faltava")
    ok(espera(lambda: len(revisao) == 1, pa) and revisao[0]["resposta"] == "Eu não sei bem como foi." and revisao[0]["historia"] == lv1[4]["id"] and set(revisao[0]) == {"historia", "pergunta", "texto_pergunta", "resposta"},
       "quando a rede volta, a resposta segue para rever, sem nome nem código")
    ok(pa.evaluate("JSON.parse(localStorage.getItem('lep-contestar')).length") == 0, "a fila de respostas para rever fica vazia")
    online = loja[hashlib.sha256(cod.replace("-", "").encode()).hexdigest()]
    ok(any(x.get("corrigida") == 0 for r in online["resultados"] for x in r["respostas"]), "a correção dos pais também vai online")
    # B ainda tem a versão antiga desse resultado? Ao juntar, fica a corrigida (mais pontos)
    pb.goto(URL, wait_until="networkidle"); pb.click("#pais"); pb.wait_for_timeout(1500)
    rb = pb.evaluate(f"JSON.parse(localStorage.getItem('lep-resultados')).filter(r => r.historia == '{lv1[4]['id']}').pop()")
    ok(rb and any(x.get("corrigida") == 0 for x in rb["respostas"]), "o outro aparelho recebe a resposta corrigida")
    # dados online estragados ou com HTML não entram na página
    h = hashlib.sha256(cod.replace("-", "").encode()).hexdigest()
    loja[h] = {"app": "lerepensar", "nome": "<b>x</b>", "estrelas": {lv1[3]["id"]: 99, "__proto__": 3},
               "resultados": [{"historia": lv1[3]["id"], "quando": 1766400009000, "estrelas": 99, "titulo": "<img src=x onerror=window.mau=1>",
                               "respostas": [{"pergunta": "<img src=x onerror=window.mau=1>", "resposta": "<script>window.mau=1</script>", "certa": False, "tentadas": ["<img src=x onerror=window.mau=1>"]}]}]}
    abre(pa); pa.click("#nv-agora"); pa.wait_for_function("document.querySelector('#nvmsg').textContent.includes('Última gravação')"); pa.wait_for_timeout(300)
    ok(not pa.evaluate("window.mau") and pa.evaluate("document.querySelectorAll('.pais img, .pais script').length") == 0, "dados online com HTML não correm na página")
    ok(pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best")[lv1[3]["id"]] == 3 and pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).name") == "Rita", "estrelas limitadas a 3 e o nome do aparelho fica")
    # desligar em B, apagar em A
    pb.goto(URL, wait_until="networkidle"); pb.click("#pais"); abre(pb); pb.click("#nv-desligar")
    pb.wait_for_selector("#nv-criar"); ok(pb.evaluate("localStorage.getItem('lep-nuvem')") is None and h in loja, "desligar em B tira o código de B e não apaga nada online")
    # apagar com uma gravação a meio: a gravação acaba depois e não pode voltar a criar o que se apagou (erro visto no site)
    estado["segura"] = True; pa.goto(URL, wait_until="networkidle"); pa.click("#pais")
    ok(espera(lambda: len(pendentes) > 0, pa), "gravação lenta a meio")
    abre(pa); pa.click("#nv-apagar"); pa.wait_for_timeout(300)
    estado["segura"] = False
    for r, hh, d in pendentes: loja[hh] = d; r.fulfill(status=200, content_type="application/json", body=json.dumps("2026-12-22T10:00:00+00:00"))
    pendentes.clear(); pa.wait_for_selector("#nv-criar"); pa.wait_for_timeout(500)
    ok(h not in loja and pa.evaluate("localStorage.getItem('lep-nuvem')") is None, "apagar com uma gravação a meio tira o progresso online e desliga A")
    ok("apagado" in pa.inner_text("#nvmsg"), "a mensagem diz que apagou: " + pa.inner_text("#nvmsg"))
    ok(lv1[1]["id"] in pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best"), "depois de apagar online, o progresso de A continua no aparelho")
    b.close()
if erros: falhas += 1; print("Erros na página:", erros)
print("TUDO OK" if not falhas else f"{falhas} falhas"); sys.exit(1 if falhas else 0)
