# Respostas que os pais marcaram com "Estava certa" (tabela lep_revisao no Supabase) e o que o corretor diz agora.
# Precisa da CLI do Supabase com sessão iniciada (ver CLAUDE.md).
# Uso: python3 tests/revisao.py                 lista as novas
#      python3 tests/revisao.py aceite 3 4      marca as respostas 3 e 4 como aceites (o corretor já as aceita)
#      python3 tests/revisao.py recusada 5      marca a 5 como recusada (a resposta estava mesmo errada)
import json, os, subprocess, sys
REF = "wibgxwnkinwhtxjyuwlp"; raiz = os.path.join(os.path.dirname(__file__), "..")
def sql(q, escrita=False):
    cmd = ["supabase", "db", "query", "--remote=" + REF, "--agent", "no", "--output-format", "json", q] + (["--yes"] if escrita else ["--read-only"])
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=raiz).stdout
    return json.loads(out[out.index("["):]) if "[" in out else []
if len(sys.argv) > 2 and sys.argv[1] in ("aceite", "recusada"):
    ids = [int(x) for x in sys.argv[2:]]
    feitas = sql(f"update public.lep_revisao set estado = '{sys.argv[1]}' where id in ({','.join(map(str, ids))}) returning id", escrita=True)
    print("marcadas como", sys.argv[1] + ":", [f["id"] for f in feitas]); sys.exit()
novas = sql("select id, criada, historia, pergunta, texto_pergunta, resposta from public.lep_revisao where estado = 'nova' order by id")
if not novas: print("Não há respostas novas para rever."); sys.exit()
av = json.loads(subprocess.run(["node", os.path.join(raiz, "tests", "avalia.js")], input=json.dumps(novas), capture_output=True, text=True).stdout)
for c in av:
    print(f"#{c['id']} {c['historia']} q{c['pergunta'] + 1} ({c.get('tipo')}) · {c['criada'][:10]}")
    print(f"   pergunta: {c['texto_pergunta']}")
    print(f"   resposta: {c['resposta']}")
    print(f"   o corretor agora diz: {c['agora']}" + (f" · {c['retorno']}" if c.get("retorno") else "") + (f" · leu {c['lido']}, a certa é {c['certa']}" if "lido" in c else ""))
    if c.get("modelo"): print(f"   resposta modelo: {c['modelo']}")
print(f"\n{len(av)} por rever. Depois de corrigir o corretor e juntar os casos a tests/casos.json: python3 tests/revisao.py aceite <ids>")
