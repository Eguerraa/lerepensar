# Testa a app instalável e a cópia do progresso no browser:
# manifest e ícones, service worker, cópia (guardar e recuperar, ficheiros inválidos ou com HTML) e a app sem internet.
# Arranca o seu próprio servidor numa porta livre e desliga-o a meio, para testar a app mesmo sem rede.
# Uso: python3 tests/pwa.py (precisa do Playwright)
import json, os, socket, subprocess, sys, tempfile, time, urllib.request
from playwright.sync_api import sync_playwright
raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
st = json.load(open(os.path.join(raiz, "stories.json")))
s = socket.socket(); s.bind(("127.0.0.1", 0)); porta = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(porta), "--bind", "127.0.0.1"], cwd=raiz, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
URL = f"http://localhost:{porta}/"
for _ in range(50):
    try: urllib.request.urlopen(URL); break
    except Exception: time.sleep(0.1)
falhas, erros = 0, []
def ok(c, m):
    global falhas; falhas += not c; print("OK   " if c else "FALHA", m)
tmp = tempfile.mkdtemp()
def ficheiro(nome, dados):
    p = os.path.join(tmp, nome); open(p, "w").write(dados if isinstance(dados, str) else json.dumps(dados)); return p
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 1100, "height": 900}, accept_downloads=True); pg = ctx.new_page()
        pg.on("pageerror", lambda x: erros.append(str(x)))
        pg.goto(URL, wait_until="networkidle"); pg.evaluate("localStorage.clear()")
        man = pg.evaluate("fetch(document.querySelector('link[rel=manifest]').href).then(r => r.json())")
        ok(man["display"] == "standalone" and man["lang"] == "pt-PT", "manifest.json com display standalone e pt-PT")
        tam = pg.evaluate("""Promise.all([...document.querySelectorAll('link[rel=apple-touch-icon]')].map(l => l.href)
          .concat(%s.map(i => new URL(i.src, location.href).href)).map(u => new Promise(ok => { const i = new Image(); i.onload = () => ok(i.naturalWidth); i.onerror = () => ok(0); i.src = u })))""" % json.dumps(man["icons"]))
        ok(tam == [180, 192, 512, 512], f"ícones com o tamanho certo {tam}")
        # service worker: instala e guarda todas as imagens das histórias
        imgs = sorted({s["img"] for s in st} | {"capa"})
        pg.evaluate("navigator.serviceWorker.ready.then(() => true)")
        pg.wait_for_function("""n => caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.keys())))).then(l => l.flat().filter(r => /\\/img\\/[^/]+\\.svg$/.test(r.url)).length >= n)""", arg=len(imgs), timeout=30000)
        ok(True, f"service worker guardou as {len(imgs)} imagens")
        pg.reload(wait_until="networkidle")
        ok(pg.evaluate("!!navigator.serviceWorker.controller"), "a página fica controlada pelo service worker")

        # cópia do progresso: progresso inventado, guardar, apagar tudo, recuperar
        a, b2 = [s["id"] for s in st if s["area"] == "portugues" and s["lv"] == 1][:2]
        res = [{"historia": a, "titulo": "T", "disciplina": "portugues", "nivel": 1, "nome": "Teste", "pontos": 6, "max": 6, "quando": 1766400000000, "estrelas": 3,
                "respostas": [{"pergunta": "P?", "resposta": "r", "tentadas": ["x", "r"], "certa": True, "tentativas": 2, "pontos": 1, "ajuda": 0, "esperado": "r"}]}]
        pg.evaluate("([p, r]) => { localStorage.setItem('lep-v1', JSON.stringify(p)); localStorage.setItem('lep-resultados', JSON.stringify(r)) }",
                    [{"name": "Teste", "best": {a: 3, b2: 2}, "ans": {}}, res])
        pg.reload(wait_until="networkidle"); pg.click("#pais"); pg.click("#mais summary")
        ok(pg.is_visible("#copia") and "Ainda não foi feita" in pg.inner_text("#copiamsg"), "página dos pais com Guardar o progresso")
        with pg.expect_download() as dl: pg.click("#guardar")
        caminho = os.path.join(tmp, dl.value.suggested_filename); dl.value.save_as(caminho)
        cop = json.load(open(caminho))
        ok(dl.value.suggested_filename.startswith("ler-e-pensar-20") and cop["app"] == "lerepensar" and cop["estrelas"] == {a: 3, b2: 2} and len(cop["resultados"]) == 1, "Guardar uma cópia descarrega o ficheiro com o progresso")
        ok("Cópia guardada" in pg.inner_text("#copiamsg"), "mensagem depois de guardar")
        pg.evaluate("localStorage.clear()"); pg.reload(wait_until="networkidle"); pg.click("#pais"); pg.click("#mais summary")
        pg.set_input_files("#ficheiro", caminho)
        pg.wait_for_function("document.querySelector('#copiamsg').textContent.includes('recuperada')")
        ok("2 histórias com estrelas e 1 resultado" in pg.inner_text("#copiamsg"), "Recuperar uma cópia: " + pg.inner_text("#copiamsg"))
        guard = pg.evaluate("JSON.parse(localStorage.getItem('lep-v1'))")
        ok(guard["best"] == {a: 3, b2: 2} and guard["name"] == "Teste", "estrelas e nome de volta no aparelho")
        pg.set_input_files("#ficheiro", caminho)
        pg.wait_for_timeout(300)
        ok(len(pg.evaluate("JSON.parse(localStorage.getItem('lep-resultados'))")) == 1, "recuperar a mesma cópia duas vezes não repete resultados")
        pg.set_input_files("#ficheiro", ficheiro("outro.json", {"ola": 1}))
        pg.wait_for_function("document.querySelector('#copiamsg').textContent.includes('não é uma cópia')")
        pg.set_input_files("#ficheiro", ficheiro("estragado.json", "isto não é json {"))
        pg.wait_for_timeout(300)
        ok("não é uma cópia" in pg.inner_text("#copiamsg"), "ficheiros que não são cópias são recusados")
        mau = {"app": "lerepensar", "estrelas": {b2: 99}, "resultados": [{"historia": b2, "quando": 1766400005000, "estrelas": 99, "pontos": "<b>x</b>", "max": 6,
               "titulo": "<img src=x onerror=window.mau=1>", "respostas": [{"pergunta": "<img src=x onerror=window.mau=1>", "resposta": "<script>window.mau=1</script>", "pontos": 0, "certa": False, "tentadas": ["<img src=x onerror=window.mau=1>"]}]}]}
        pg.set_input_files("#ficheiro", ficheiro("mau.json", mau))
        pg.wait_for_function("document.querySelector('#copiamsg').textContent.includes('recuperada')")
        pg.wait_for_timeout(300)
        ok(not pg.evaluate("window.mau") and pg.evaluate("document.querySelectorAll('.pais img, .pais script').length") == 0, "uma cópia com HTML não corre nada na página")
        ok(pg.evaluate("JSON.parse(localStorage.getItem('lep-v1')).best")[b2] == 3, "estrelas acima de 3 ficam em 3")

        # sem internet: desliga o servidor e volta a abrir a app
        srv.terminate(); srv.wait()
        pg.goto(URL, wait_until="load")
        pg.wait_for_selector('[data-area="portugues"]', timeout=10000)
        ok(True, "sem servidor, o menu abre")
        for area in ("portugues", "matematica", "estudo"):
            pg.goto(URL, wait_until="load"); pg.click(f'[data-area="{area}"]')
            sid = [s["id"] for s in st if s["area"] == area and s["lv"] == 1][-1]
            pg.click(f'[data-go="{sid}"]')
            pg.wait_for_function("[...document.images].length && [...document.images].every(i => i.complete)")
            bons = pg.evaluate("[...document.images].every(i => i.naturalWidth > 0)")
            ok(bons and pg.is_visible(".reader .txt"), f"sem servidor, a história {sid} abre com imagem")
        b.close()
finally:
    if srv.poll() is None: srv.terminate()
if erros: falhas += 1; print("Erros na página:", erros)
print("TUDO OK" if not falhas else f"{falhas} falhas"); sys.exit(1 if falhas else 0)
