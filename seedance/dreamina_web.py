"""Dreamina pelo site (Chrome de verdade), para quando a CLI sofre bloqueio de risco (erro 20046) ou para conferir/gerar pelo canvas.

    python seedance/dreamina_web.py abrir [URL]     # abre o Chrome do perfil com porta 9333 e deixa aberto (login na 1ª vez)
    python seedance/dreamina_web.py foto [arquivo]  # captura a tela da aba do Dreamina (para conferir a interface)
    python seedance/dreamina_web.py texto           # texto visível da página (botões, mensagens de erro)

Perfil próprio em %USERPROFILE%\\.dreamina-lote\\perfis\\<DREAMINA_PROFILE> (não mexe nos outros Chromes). Na 1ª vez o usuário faz o
login no site com a sua conta; depois fica salvo.
"""
import os, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do repositório
from kit.config import env_para_ambiente  # noqa: E402
env_para_ambiente("DREAMINA_")  # DREAMINA_PROFILE e DREAMINA_WEB_PORTA do .env

CHROMES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",  # Mac
           str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome")]
CHROME = next((c for c in CHROMES if Path(c).exists()), None) or shutil.which("google-chrome") or CHROMES[0]
PERFIL = Path.home() / ".dreamina-lote" / "perfis" / (os.environ.get("DREAMINA_WEB_PERFIL") or os.environ.get("DREAMINA_PROFILE") or "principal")
PORTA = int(os.environ.get("DREAMINA_WEB_PORTA", "9333"))  # outra conta = outro perfil e outra porta
CANVAS = os.environ.get("DREAMINA_CANVAS") or "https://dreamina.capcut.com/ai-tool/ai-canvas"  # ou passe a URL do seu canvas


def aba(p):
    nav = p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA}")
    for ctx in nav.contexts:
        for pg in ctx.pages:
            if "dreamina" in pg.url or "capcut" in pg.url:
                return nav, pg
    return nav, nav.contexts[0].pages[0]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "abrir"
    if cmd == "abrir":
        PERFIL.mkdir(parents=True, exist_ok=True)
        url = sys.argv[2] if len(sys.argv) > 2 else CANVAS
        subprocess.Popen([CHROME, f"--user-data-dir={PERFIL}", f"--remote-debugging-port={PORTA}", "--no-first-run",
                          "--no-default-browser-check", "--start-maximized", url])
        print("Chrome aberto:", url)
        return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav, pg = aba(p)
        if cmd == "foto":
            dst = sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).with_name("_dreamina_tela.png"))
            pg.screenshot(path=dst)
            print(pg.url, "->", dst)
        elif cmd == "texto":
            print(pg.url)
            print(pg.inner_text("body")[:6000])


if __name__ == "__main__":
    main()
