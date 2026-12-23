"""Catálogo oficial de Style / Camera motion / Palette / Camera do Dreamina (ferramentas de consistência do canvas) e os
vídeos de prévia de cada preset. Só LEITURA: não cria nó, não gera, não gasta crédito.
    python seedance/presets_dreamina.py [porta]      (padrão 9333 = Chrome do Dreamina, logado e com um canvas aberto)
Saída: referencias/dreamina-presets/catalogo.json, camera/<id>.mp4, estilo/<id>.mp4 e camera_mosaico.mp4 (20 movimentos
rotulados). Regras de uso: receitas/seedance-estilo-camera.md
"""
import json, shutil, subprocess, sys, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 9333
DST = Path(__file__).resolve().parents[1] / "referencias" / "dreamina-presets"


def pagina(p):
    nav = p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA}")
    return next(pg for c in nav.contexts for pg in c.pages if "ai-canvas" in pg.url)


def main():
    with sync_playwright() as p:
        pg = pagina(p)
        specs = json.loads(pg.evaluate("async()=>(await fetch('/octo_api/v1/generation_specs',{credentials:'include'})).text()"))["data"]
        itens = specs["tool_presets"]["items"]
        refs = [{"kind": i["kind"], "id": i["id"]} for i in itens if i["kind"] in ("camera_motion", "style")]
        proj = pg.url.rstrip("/").split("/")[-1].split("?")[0]
        prev = json.loads(pg.evaluate("""async ([proj, refs]) => (await fetch('/octo_api/v1/resource/batch_get', {method:'POST',
            credentials:'include', headers:{'content-type':'application/json'},
            body: JSON.stringify({project_id: proj, resource_ids: [], tool_preset_refs: refs})})).text()""", [proj, refs]))
    suporte = {}
    for m in specs["models"]:
        for modo, cfg in (m.get("modes") or {}).items():
            if isinstance(cfg, dict) and cfg.get("tool_kinds") and "seedance_2.5" in str(m.get("model")):
                suporte[f"{m['model']}/{modo}"] = {"tool_kinds": cfg["tool_kinds"], "tool_max_counts": cfg.get("tool_max_counts")}
    DST.mkdir(parents=True, exist_ok=True)
    cat = [{k: v for k, v in i.items() if k not in ("thumbnail_url", "keyframe_urls")} for i in itens]
    (DST / "catalogo.json").write_text(json.dumps({"seedance_2.5": suporte, "presets": cat}, ensure_ascii=False, indent=1), encoding="utf-8")
    for pv in prev["data"]["tool_preset_previews"]:
        k, i = pv["preset"]["kind"], pv["preset"]["id"]
        pasta = DST / ("camera" if k == "camera_motion" else "estilo")
        pasta.mkdir(exist_ok=True)
        url = pv["media"].get("download_url") or pv["media"]["url"]
        (pasta / f"{i}.mp4").write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read())
        print("ok", k, i, flush=True)
    mosaico()


def mosaico():
    ids = sorted(f.stem for f in (DST / "camera").glob("*.mp4"))[:20]
    shutil.copy(Path(__file__).resolve().parents[1] / "fontes/Montserrat-Black.ttf", DST / "_f.ttf")
    ins, fil = [], []
    for n, i in enumerate(ids):
        ins += ["-stream_loop", "1", "-i", f"camera/{i}.mp4"]
        fil.append(f"[{n}:v]fps=30,scale=432:432,trim=0:4.2,setpts=PTS-STARTPTS,drawtext=fontfile=_f.ttf:text='{i}':x=10:y=10:"
                   f"fontsize=26:fontcolor=white:box=1:boxcolor=black@0.6[v{n}]")
    lay = "|".join(f"{(k % 5) * 432}_{(k // 5) * 432}" for k in range(len(ids)))
    fil.append("".join(f"[v{k}]" for k in range(len(ids))) + f"xstack=inputs={len(ids)}:layout={lay}[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[o]", "-t", "4.2",
                    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "camera_mosaico.mp4"], cwd=DST, check=True)
    (DST / "_f.ttf").unlink()
    print(DST / "camera_mosaico.mp4")


if __name__ == "__main__":
    main()
