#!/usr/bin/env python3
"""Lê os vídeos de uma pasta: ficha técnica (JSON) + folha de quadros com o tempo de cada um.

uso: python analisar.py PASTA_DOS_VIDEOS PASTA_DE_SAIDA
"""
import json, math, os, subprocess, sys
from pathlib import Path

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")
EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".mts", ".3gp"}


def ficha(arq):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(arq)],
                       capture_output=True, text=True, encoding="utf-8", check=True)
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    giro = next((int(float(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
    w, h = v["width"], v["height"]
    if giro % 180:
        w, h = h, w
    a, b = map(int, v["avg_frame_rate"].split("/"))
    return {
        "arquivo": Path(arq).name, "largura": w, "altura": h,
        "fps": round(a / b, 2) if b else 0,
        "duracao": round(float(v.get("duration") or d["format"]["duration"]), 2),
        "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
        "gravado": d["format"].get("tags", {}).get("creation_time", "")[:19],
        "audio": any(s["codec_type"] == "audio" for s in d["streams"]),
    }


def fonte():
    for f in ("C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ":fontfile='" + f.replace(":", "\\:") + "'"
    return ""


def folha(arq, info, saida):
    """No máximo 24 quadros por vídeo, com o tempo (s) escrito em cada um."""
    passo = max(0.75, info["duracao"] / 24)
    linhas = max(1, math.ceil(info["duracao"] / passo / 8))
    lado = "-2:320" if info["altura"] > info["largura"] else "320:-2"
    vf = (f"fps=1/{passo}:round=down:start_time=0,scale={lado},"
          f"drawtext=text='%{{pts\\:flt}}'{fonte()}:x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,"
          f"tile=8x{linhas}:padding=3")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(arq), "-vf", vf, "-frames:v", "1", str(saida)], check=True)


def main():
    origem, destino = Path(sys.argv[1]), Path(sys.argv[2])
    destino.mkdir(parents=True, exist_ok=True)
    fichas = []
    for arq in sorted(p for p in origem.iterdir() if p.suffix.lower() in EXT):
        try:
            info = ficha(arq)
            folha(arq, info, destino / f"{arq.stem}.jpg")
        except (subprocess.CalledProcessError, StopIteration) as e:
            print(f"FALHOU {arq.name}: {e}")
            continue
        fichas.append(info)
        print("{arquivo}: {largura}x{altura} {fps}fps {duracao}s {gravado} hdr={hdr} audio={audio}".format(**info), flush=True)
    (destino / "fichas.json").write_text(json.dumps(fichas, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(fichas)} videos, {sum(f['duracao'] for f in fichas):.0f}s de material")


if __name__ == "__main__":
    main()
