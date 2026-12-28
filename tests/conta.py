# Testa a entrada com email (Supabase Auth com código de 6 algarismos) e a gravação na conta, com um Supabase simulado:
# os pedidos a /auth/v1/* e /rest/v1/rpc/* são respondidos por este teste. Dois browsers fazem de dois aparelhos.
# Uso: python3 -m http.server 8000 (noutra janela) e depois python3 tests/conta.py [url]
import hashlib, json, os, re, sys, itertools
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
raiz = os.path.join(os.path.dirname(__file__), "..")
st = json.load(open(os.path.join(raiz, "stories.json")))
html = open(os.path.join(raiz, "index.html")).read()
NURL = re.search(r"const NUVEM=\{url:'([^']*)',chave:'([^']*)'", html).group(1).rstrip("/")
EMAIL, CODIGO = "pais@exemplo.pt", "482913"
n = itertools.count(1)
contas = {}      # email -> {"id": ..., "dados": ...}
acessos = {}     # access token -> email
refreshes = {}   # refresh token -> email (cada um só serve uma vez)
codigos = {}     # código da família (sha-256) -> dados
pedidos = []
def tokens(email):
    k = next(n); a, r = f"A{k}", f"R{k}"; acessos[a] = email; refreshes[r] = email
    return {"access_token": a, "refresh_token": r, "expires_in": 3600, "token_type": "bearer", "user": {"id": contas[email]["id"], "email": email}}
def resp(route, v, status=200): route.fulfill(status=status, content_type="application/json", body=json.dumps(v))
def authr(route, request):
    caminho = request.url.split("/auth/v1/", 1)[1]; corpo = json.loads(request.post_data or "{}"); pedidos.append(caminho.split("?")[0])
    if caminho == "otp":
        if "@" not in corpo.get("email", ""): return resp(route, {"error_code": "validation_failed"}, 400)
        contas.setdefault(corpo["email"], {"id": f"u{next(n)}", "dados": None}); return resp(route, {})
    if caminho == "verify":
        if corpo.get("type") != "email" or corpo.get("token") != CODIGO or corpo.get("email") not in contas: return resp(route, {"error_code": "otp_expired"}, 403)
        return resp(route, tokens(corpo["email"]))
    if caminho.startswith("token?grant_type=refresh_token"):
        email = refreshes.pop(corpo.get("refresh_token"), None)
        return resp(route, tokens(email)) if email in contas else resp(route, {"error_code": "refresh_token_not_found"}, 400)
    if caminho == "logout": return route.fulfill(status=204, body="")
    return resp(route, {}, 404)
def rpc(route, request):
    fn = request.url.rsplit("/", 1)[1]; corpo = json.loads(request.post_data or "{}"); pedidos.append(fn)
    email = acessos.get((request.headers.get("authorization") or "").replace("Bearer ", ""))
    if fn.startswith("lep_conta_"):
        if not email or email not in contas: return resp(route, {"message": "sem sessao"}, 401)
        if fn == "lep_conta_ler": return resp(route, contas[email]["dados"])
        if fn == "lep_conta_guardar": contas[email]["dados"] = corpo["dados"]; return resp(route, "2026-12-28T10:00:00+00:00")
        if fn == "lep_conta_apagar": contas.pop(email); return resp(route, True)
    h = hashlib.sha256((corpo.get("codigo") or "").encode()).hexdigest()
    if fn == "lep_ler": return resp(route, codigos.get(h))
    if fn == "lep_guardar": codigos[h] = corpo["dados"]; return resp(route, "2026-12-28T10:00:00+00:00")
    if fn == "lep_contestar": return resp(route, True)
    return resp(route, {}, 404)
def resposta(q):
    if "frase" in q: return q["model"]
    if q["t"] == "hora": return q["a"].replace(":", "h")
    if q["t"] == "num": return str(q["a"]).replace(".", ",") + " " + q.get("unit", "")
    return q["model"]
def joga(pg, s):
    pg.goto(URL, wait_until="networkidle"); pg.click(f'[data-area="{s["area"]}"]'); pg.click(f'[data-go="{s["id"]}"]')
    for i, q in enumerate(s["qs"]):
        if q["t"] == "mc": pg.click(f'[data-q="{i}"][data-o="{q["a"]}"]'); continue
        if q["t"] == "ordenar":
            for k in range(len(q["o"])): pg.click(f'[data-ord="{i}:{k}"]')
            continue
        if q["t"] == "ligar":
            for r, par in enumerate(q["pares"]): pg.evaluate("([s, v]) => [...document.querySelectorAll(s)].find(b => b.dataset.v === v).click()", [f'[data-lig="{i}:{r}"]', par[1]])
            pg.click(f'[data-ligok="{i}"]'); continue
        sel = f'#in-{s["id"]}-{i}'; pg.fill(sel, resposta(q))
        if q["t"] == "txt": pg.click(f'[data-f="{i}"] button')
        else: pg.press(sel, "Enter")
    pg.click("#fin")
falhas, erros = 0, []
def ok(c, m):
    global falhas; falhas += not c; print("OK   " if c else "FALHA", m)
def espera(cond, pg, ms=5000):
    for _ in range(ms // 100):
        if cond(): return True
        pg.wait_for_timeout(100)
    return cond()
def msg(pg, t): pg.wait_for_function("t => (document.querySelector('#ctmsg') || {}).textContent?.includes(t)", arg=t)
lv1 = [s for s in st if s["area"] == "portugues" and s["lv"] == 1]
with sync_playwright() as p:
    b = p.chromium.launch()
    A = b.new_context(service_workers="block"); B = b.new_context(service_workers="block")
    for c in (A, B): c.route(NURL + "/auth/v1/**", authr); c.route(NURL + "/rest/v1/rpc/*", rpc)
    # a entrada com email pode estar desligada no site (email:false até o envio estar configurado): o teste liga-a
    def liga(route, request):
        r = route.fetch(); route.fulfill(response=r, body=r.text().replace("email:false", "email:true"))
    for c in (A, B): c.route(re.compile(r".*/(index\.html)?(\?.*)?$"), liga)
    pa, pb = A.new_page(), B.new_page()
    for pg in (pa, pb): pg.on("pageerror", lambda x: erros.append(str(x))); pg.on("dialog", lambda d: d.accept())
    # A: progresso no aparelho e um código da família antigo, com outra história online
    cod = "K7QMK7QMK7QMK7QM"
    codigos[hashlib.sha256(cod.encode()).hexdigest()] = {"app": "lerepensar", "nome": "Rita", "estrelas": {lv1[1]["id"]: 2},
        "resultados": [{"historia": lv1[1]["id"], "quando": 1766400005000, "pontos": 4, "max": 6, "estrelas": 2, "respostas": []}]}
    pa.goto(URL, wait_until="networkidle"); pa.evaluate("localStorage.clear()")
    res = [{"historia": lv1[0]["id"], "titulo": "T", "nome": "Rita", "pontos": 6, "max": 6, "quando": 1766400000000, "estrelas": 3, "respostas": []}]
    pa.evaluate("([p, r, c]) => { localStorage.setItem('lep-v1', JSON.stringify(p)); localStorage.setItem('lep-resultados', JSON.stringify(r)); localStorage.setItem('lep-nuvem', JSON.stringify({codigo: c})) }",
                [{"name": "rita", "best": {lv1[0]["id"]: 3}, "ans": {}}, res, cod])
    pa.reload(wait_until="networkidle"); pa.click("#pais")
    ok(pa.is_visible("#ct-email"), "a página dos pais começa com o email, no topo")
    top = pa.evaluate("[...document.querySelectorAll('.pais input, .pais button')].filter(e => e.offsetParent)[0].id")
    ok(top == "ct-email", f"o primeiro campo da página dos pais é o email ({top})")
    pa.fill("#ct-email", "isto-nao-e-email"); pa.click("#ct-eform button"); msg(pa, "não parece certo"); ok(True, "email mal escrito é recusado antes de enviar")
    pa.fill("#ct-email", " Pais@Exemplo.pt "); pa.click("#ct-eform button"); pa.wait_for_selector("#ct-cod")
    ok(EMAIL in contas and EMAIL in pa.inner_text(".pais"), "pede o código para o email (em minúsculas e sem espaços) e mostra para onde foi")
    pa.fill("#ct-cod", "111111"); pa.click("#ct-cform button"); msg(pa, "não está certo"); ok(True, "código errado é recusado")
    pa.fill("#ct-cod", "482 913"); pa.click("#ct-cform button"); msg(pa, "Entraste")
    ok("pais@exemplo.pt" in pa.inner_text("#copia"), "depois de entrar, a página mostra o email")
    v = pa.evaluate("JSON.parse(localStorage.getItem('lep-v1'))")
    ok(v["best"] == {lv1[0]["id"]: 3, lv1[1]["id"]: 2}, "o progresso do código da família juntou-se ao do aparelho")
    ok(pa.evaluate("localStorage.getItem('lep-nuvem')") is None, "o código da família deixa de ser usado neste aparelho")
    d = contas[EMAIL]["dados"]
    ok(d and d["estrelas"] == v["best"] and len(d["resultados"]) == 2 and d["nome"] == "Rita", "tudo ficou gravado na conta (e o nome com maiúscula)")
    # B, vazio, entra com o mesmo email
    pb.goto(URL, wait_until="networkidle"); pb.evaluate("localStorage.clear()"); pb.reload(wait_until="networkidle"); pb.click("#pais")
    pb.fill("#ct-email", EMAIL); pb.click("#ct-eform button"); pb.wait_for_selector("#ct-cod"); pb.fill("#ct-cod", CODIGO); pb.click("#ct-cform button"); msg(pb, "Entraste")
    ok(pb.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best") == v["best"], "B entrou com o email e recebeu o progresso de A")
    joga(pb, lv1[2])
    ok(espera(lambda: len((contas[EMAIL]["dados"] or {}).get("resultados", [])) == 3, pb), "a história feita em B ficou na conta sem carregar em nada")
    # A com o access token expirado: renova com o refresh token e grava
    pa.evaluate("localStorage.setItem('lep-conta', JSON.stringify({...JSON.parse(localStorage.getItem('lep-conta')), expira: 1}))")
    antes = pedidos.count("token"); pa.goto(URL, wait_until="networkidle")
    ok(espera(lambda: lv1[2]["id"] in pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best"), pa) and pedidos.count("token") == antes + 1, "A renovou a sessão sozinho e recebeu a história de B")
    # sessão que já não serve: a página pede para entrar outra vez
    pa.evaluate("localStorage.setItem('lep-conta', JSON.stringify({...JSON.parse(localStorage.getItem('lep-conta')), expira: 1, refresh: 'R-velho'}))")
    pa.goto(URL, wait_until="networkidle"); pa.wait_for_timeout(500); pa.click("#pais")
    ok(espera(lambda: "A sessão terminou" in pa.inner_text("#copia"), pa) and pa.evaluate("localStorage.getItem('lep-v1')") is not None, "sessão que acabou: pede para entrar outra vez e o progresso fica no aparelho")
    ok(pa.input_value("#ct-email") == EMAIL, "o email já vem escrito")
    pa.click("#ct-eform button"); pa.wait_for_selector("#ct-cod"); pa.fill("#ct-cod", CODIGO); pa.click("#ct-cform button"); msg(pa, "Entraste")
    # sair em B: não grava mais
    pb.goto(URL, wait_until="networkidle"); pb.click("#pais"); pb.click("#mais summary"); pb.click("#ct-sair"); pb.wait_for_selector("#ct-email")
    ok(pb.evaluate("JSON.parse(localStorage.getItem('lep-conta'))") == {"email": EMAIL} and "logout" in pedidos, "sair em B termina a sessão e guarda só o email")
    feitos = len(pedidos); joga(pb, lv1[3]); pb.wait_for_timeout(500)
    ok(not [x for x in pedidos[feitos:] if x.startswith("lep_conta")], "depois de sair, B não grava na conta")
    # apagar a conta em A: o aparelho fica com tudo
    pa.click("#mais summary"); pa.click("#ct-apagar"); msg(pa, "apagados")
    ok(EMAIL not in contas and pa.evaluate("localStorage.getItem('lep-conta')") is None, "apagar a conta tira a conta e o progresso online")
    ok(len(pa.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best")) == 3, "neste aparelho fica tudo como estava")
    ok(not erros, "sem erros de JavaScript" + (": " + "; ".join(erros) if erros else ""))
    b.close()
print("TUDO OK" if not falhas else f"{falhas} FALHAS"); sys.exit(1 if falhas else 0)
