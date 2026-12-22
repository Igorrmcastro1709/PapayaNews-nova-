#!/usr/bin/env python3
"""Deploy do site PapayaNews para o projeto Vercel papayanews-site (produção).
Uso: python3 deploy.py [--only-upload-test]
Sobe TODOS os arquivos do inventário e cria o deployment referenciando SHA1/tamanho.
"""
import base64, hashlib, json, os, subprocess, sys

SITE = "/home/hatch/workspace/papayanews/site"
TEAM = "team_brldN0h06T8gjVWhjOauF6ny"
PROJECT = "prj_VrdNUSfpmcr4jbR2i9Zvlg1x96cx"
FILES = [
    "index.html",
    "en/index.html",
    "es/index.html",
    "auditoria/index.html",
    "indicar/index.html",
    "selecao/index.html",
    "selecao-01/index.html",
    "selecao-01/assets/logo-mamao.png",
    "selecao-01/assets/mascotes.jpg",
    "selecao-01/assets/amazon.jpg",
    "selecao-01/assets/thinkingmachines.png",
    "selecao-01/assets/hindsight.png",
    "selecao-01/assets/langbot.png",
    "selecao-01/assets/weave.png",
    "editor/index.html",
    "editor/assets/logo-mamao.png",
    "editor/assets/mascotes.jpg",
    "empresas/index.html",
    "empresas/assets/logo-mamao.png",
    "empresas/assets/mascotes.jpg",
    "mascotes.jpg",
    "loop-mascotes.mp4.part0",
    "loop-mascotes.mp4.part1",
    "loop-mascotes.mp4.part2",
    "loop-mascotes.mp4.part3",
    "loop-mascotes.mp4.part4",
    "loop-poster.jpg",
    "igor.jpg",
    "logo-mamao.png",
    "camiseta-londres.jpg",
    "camiseta-roland.jpg",
    "camiseta-loop.jpg",
    "camiseta-deploy.jpg",
    "camiseta-producao.jpg",
    "camiseta-clube.jpg",
    "garimpo.jpg",
    "mascotes-cena.jpg",
    "selecao-01/assets/capa-selecao.jpg",
    "selecao-02/index.html",
    "selecao-02/assets/logo-mamao.png",
    "selecao-02/assets/capa-selecao.jpg",
]

def call_tool(name, args):
    r = subprocess.run(
        ["/opt/hatch/bin/vercel", "call-tool", "--name", name,
         "--arguments-json", json.dumps(args)],
        capture_output=True, text=True, timeout=300)
    out = (r.stdout or "") + (r.stderr or "")
    try:
        d = json.loads(r.stdout)
    except Exception:
        raise RuntimeError(f"{name}: saída não-JSON: {out[:400]}")
    if d.get("isError"):
        raise RuntimeError(f"{name}: {json.dumps(d.get('structuredContent', {}))[:400]}")
    return d

def main():
    test_only = "--only-upload-test" in sys.argv
    refs = []
    for rel in FILES:
        path = os.path.join(SITE, rel)
        data = open(path, "rb").read()
        sha = hashlib.sha1(data).hexdigest()
        call_tool("upload_file", {
            "teamId": TEAM,
            "xVercelDigest": sha,
            "contentLength": len(data),
            "requestBody": base64.b64encode(data).decode(),
        })
        refs.append({"file": rel, "sha": sha, "size": len(data)})
        print(f"ok upload {rel} ({len(data)} bytes)")
        if test_only:
            print("teste de upload OK — parando antes do deployment")
            return
    d = call_tool("create_deployment", {
        "teamId": TEAM,
        "requestBody": {
            "name": "papayanews-site",
            "project": PROJECT,
            "target": "production",
            "files": refs,
        },
    })
    print(json.dumps(d.get("structuredContent", d), ensure_ascii=False)[:800])

if __name__ == "__main__":
    main()
