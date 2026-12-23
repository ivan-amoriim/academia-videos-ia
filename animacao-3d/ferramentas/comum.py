"""Caminhos e utilidades das ferramentas da animação 3D (registrar, stills, render, montar)."""
import os, re, shutil, subprocess, sys
from pathlib import Path

APP = Path(__file__).resolve().parent.parent          # academia-videos-ia/animacao-3d
RAIZ = APP.parent                                      # academia-videos-ia
PROJETOS = RAIZ / "projetos"
VIDEOS = APP / "src" / "videos"
EXEMPLOS = {"exemplo-gato": APP / "src/exemplos/gato/story.ts", "exemplo-castelo": APP / "src/exemplos/castelo/story.ts"}

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def id_composicao(nome):
    """Nome do projeto -> id da composição no Remotion (só letras, números e hífen)."""
    return re.sub(r"[^A-Za-z0-9-]", "-", nome)


def alvo(nome):
    """(id da composição, pasta de saída, arquivo story.ts) de um projeto ou de um exemplo."""
    if nome in EXEMPLOS:
        return nome, APP / "out" / nome, EXEMPLOS[nome]
    if not (VIDEOS / nome / "Cena.tsx").exists():
        raise SystemExit(f"não achei animacao-3d/src/videos/{nome}/Cena.tsx. Crie o projeto com: "
                         f"python kit/novo.py {nome} --formato animacao3d   (ou use exemplo-gato / exemplo-castelo)")
    return id_composicao(nome), PROJETOS / nome, VIDEOS / nome / "story.ts"


def total_quadros(story):
    """Lê o TOTAL (em quadros) do story.ts: aceita 'TOTAL = 1110' e 'TOTAL = 12 * FPS'."""
    txt = story.read_text(encoding="utf-8")
    m = re.search(r"export const (?:TOTAL|BRIDGE_FRAMES)\s*=\s*([0-9.\s*+/()FPS]+);", txt)
    if not m:
        return None
    try:
        return int(round(eval(m.group(1).replace("FPS", "30"), {"__builtins__": {}})))
    except Exception:
        return None


def npx():
    exe = shutil.which("npx") or shutil.which("npx.cmd")
    if not exe:
        raise SystemExit("falta o Node.js (npx). Instale com:  winget install OpenJS.NodeJS.LTS   (no Mac: brew install node)   e depois, na pasta animacao-3d:  npm install")
    if not (APP / "node_modules" / "remotion").exists():
        raise SystemExit("faltam os pacotes da animação 3D. Rode uma vez:  cd animacao-3d  e  npm install")
    return exe


def chrome():
    """Chrome instalado (o render usa a GPU dele com --gl angle no Windows). Sem ele, o Remotion baixa o próprio."""
    for p in (os.environ.get("CHROME_EXE", ""), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if p and Path(p).exists():
            return p
    return None


def flags_navegador():
    f = ["--gl", "angle"] if os.name == "nt" else []
    c = chrome()
    return f + (["--browser-executable", c] if c else [])


def remotion(*args):
    """Roda o Remotion com uma pasta temporária curta (caminhos longos ou com espaço quebravam o render) e limpa no fim."""
    import registrar
    registrar.registrar()
    tmp = Path(os.environ.get("REMOTION_TMP", r"C:\remotion-tmp" if os.name == "nt" else "/tmp/remotion-tmp"))
    tmp.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TEMP": str(tmp), "TMP": str(tmp), "TMPDIR": str(tmp)}
    try:
        r = subprocess.run([npx(), "remotion", *args], cwd=APP, env=env)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode:
        raise SystemExit(r.returncode)
