#!/usr/bin/env python3
"""Monta o reel a partir de um plano JSON (formato no SKILL.md).

uso: python montar.py plano.json saida.mp4 [--rascunho]

Cada trecho e cada transição vira uma peça codificada uma única vez, direto do original, e no fim
as peças são só coladas. Peça pronta não é refeita: se parar no meio, rode de novo.
"""
import hashlib, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analisar import FFMPEG, ficha

LIMITE = 120.0
# nome no plano -> (xfade, duração padrão em s)
TRANSICOES = {"corte": (None, 0), "dissolver": ("fade", 0.5), "escuro": ("fadeblack", 0.6),
              "claro": ("fadewhite", 0.4), "chicote": ("slideleft", 0.27)}
HDR = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")


def erro(msg):
    sys.exit("PLANO INVALIDO: " + msg)


def rodar(args):
    r = subprocess.run([FFMPEG, "-v", "error", "-y", *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg falhou:\n" + r.stderr[-3000:])


def tela(plano, usados, rascunho):
    """Tamanho final: segue o melhor original usado. Nunca reduz um original 2K/4K."""
    ax, ay = map(int, plano.get("formato", "9:16").split(":"))
    menor = max(min(f["largura"], f["altura"] * ax / ay) if ax <= ay else min(f["altura"], f["largura"] * ay / ax)
                for f in usados)
    base = plano.get("resolucao") or (2160 if menor > 1440 else 1440 if menor > 1080 else 1080)
    if rascunho:
        base = 540
    par = lambda n: int(round(n / 2)) * 2
    return (base, par(base * ay / ax)) if ax <= ay else (par(base * ax / ay), base)


def cor(c, k):
    """k = intensidade do visual da referência: sombras verde-azuladas, luzes quentes, preto profundo."""
    p = lambda v: f"{v * k:.4f}"
    f = [f"eq=contrast={1 + .07 * k:.4f}:saturation={1 + .10 * k:.4f}:gamma={c.get('luz', 1.0)}",
         f"colorbalance=rs={p(-.07)}:gs={p(.01)}:bs={p(.05)}:rm={p(.03)}:bm={p(-.03)}:rh={p(.06)}:gh={p(.02)}:bh={p(-.08)}"]
    calor = c.get("calor", 0)
    if calor:
        f.append(f"colorbalance=rm={calor * .15:.4f}:bm={-calor * .15:.4f}")
    return ",".join(f)


def cadeia(c, info, ini, n, W, H, fps, plano):
    """Filtros que entregam os quadros [ini, ini+n) do trecho, já no formato final."""
    fx, fy = c.get("foco", [0.5, 0.5])
    k = c.get("cor", plano.get("cor", 0.6))
    s = (f"setpts=PTS/{c.get('velocidade', 1)},fps={fps}:start_time=0,tpad=start_mode=clone:start_duration={c.get('atraso', 0)}"
         f":stop_mode=clone:stop_duration=1,trim=end_frame={n},")
    if info["hdr"]:
        s += HDR
    if plano.get("limpeza", True):  # tira ruído leve e devolve nitidez, sem borrar movimento nem pele
        s += "hqdn3d=2:1.5:4:3,cas=0.25,"
    cabe = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{fx}:(ih-oh)*{fy}"
    if c.get("encaixe") == "inteiro":  # mostra o quadro todo sobre o próprio fundo desfocado
        s += (f"split[a][b];[a]scale={W // 8 * 2}:{H // 8 * 2}:force_original_aspect_ratio=increase,"
              f"crop={W // 8 * 2}:{H // 8 * 2},gblur=sigma={W / 60:.1f},eq=brightness=-0.12,scale={W}:{H}[f];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[g];[f][g]overlay=(W-w)/2:(H-h)/2,")
    else:
        s += cabe + ","
    s += f"setsar=1,format=gbrp,{cor(c, k)},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
    s += "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,"
    z = c.get("zoom", 0)  # 0.05 = aproxima 5% ao longo do trecho; negativo afasta
    if z:
        prog = f"(on+{ini})/{c['_n']}"
        m = f"({abs(z)}*{prog if z > 0 else '(1-' + prog + ')'}/2)"
        s += (f"perspective=x0=W*{m}:y0=H*{m}:x1=W*(1-{m}):y1=H*{m}:x2=W*{m}:y2=H*(1-{m}):"
              f"x3=W*(1-{m}):y3=H*(1-{m}):interpolation=cubic:eval=frame,")
    if k:
        s += f"vignette=angle={.35 * k:.3f},"
    g = plano.get("grao", 0)
    if g:
        s += f"noise=alls={g}:allf=t,"
    return s + f"settb=1/{fps},setpts=N"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rascunho = "--rascunho" in sys.argv
    arq_plano, saida = Path(args[0]), Path(args[1])
    plano = json.loads(arq_plano.read_text(encoding="utf-8"))
    pasta = (arq_plano.parent / plano.get("pasta", ".")).resolve()
    cs, fps = plano["trechos"], plano.get("fps", 30)
    infos = {}
    for i, c in enumerate(cs):
        if c["arquivo"] not in infos:
            infos[c["arquivo"]] = ficha(pasta / c["arquivo"])
        info, vel = infos[c["arquivo"]], c.get("velocidade", 1)
        c["_n"] = round(c["duracao"] * fps)
        if (c.get("atraso") or c.get("sobrepor")) and i:
            erro("atraso e sobrepor so funcionam no primeiro trecho")
        if c["inicio"] + (c["duracao"] - c.get("atraso", 0)) * vel > info["duracao"] + 0.05:
            erro(f"trecho {i + 1} ({c['arquivo']}) passa do fim do video ({info['duracao']}s)")
        if info["fps"] * vel < fps * 0.95 and vel < 1:
            print(f"aviso: trecho {i + 1} a {vel}x repete quadros ({info['fps']}fps); camera lenta lisa pede 60fps")
        if c.get("passagem") and (c.get("transicao", "corte") != "corte" or i == len(cs) - 1):
            erro(f"trecho {i + 1}: passagem pede corte seco e um trecho depois")
        nome = c.get("transicao", "corte") if i < len(cs) - 1 else "corte"
        if nome not in TRANSICOES:
            erro(f"transicao '{nome}' nao existe; use {', '.join(TRANSICOES)}")
        c["_x"], padrao = TRANSICOES[nome]
        c["_t"] = round(c.get("transicao_dur", padrao) * fps) if c["_x"] else 0
    for i, c in enumerate(cs):
        c["_e"] = cs[i - 1]["_t"] if i else 0
        if c["_n"] - c["_e"] - c["_t"] < 1:
            erro(f"trecho {i + 1} e curto demais para as transicoes dele")
    total = sum(c["_n"] - c["_t"] for c in cs) / fps
    limite = float(plano.get("limite", LIMITE))
    if total > limite:
        erro(f"reel com {total:.1f}s; o limite e {limite:.0f}s")

    W, H = tela(plano, infos.values(), rascunho)
    lado = min(W, H)
    taxa = 50 if lado >= 2160 else 28 if lado >= 1440 else 16
    enc = ["-an", "-c:v", "libx264", "-preset", "veryfast" if rascunho else "medium", "-crf", 26 if rascunho else 18,
           "-maxrate", f"{taxa}M", "-bufsize", f"{taxa * 2}M", "-profile:v", "high", "-g", fps, "-bf", 2,
           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-color_range", "tv", "-video_track_timescale", 90000]
    print(f"{W}x{H} {fps}fps, {total:.1f}s, {len(cs)} trechos")

    def entrada(c, ini, n):
        vel = c.get("velocidade", 1)
        return ["-ss", f"{c['inicio'] + ini / fps * vel:.4f}", "-t", f"{n / fps * vel + 0.5:.4f}", "-i", pasta / c["arquivo"]]

    trab = saida.parent / "trabalho" / (saida.stem + ("-rascunho" if rascunho else ""))
    trab.mkdir(parents=True, exist_ok=True)
    pecas = []

    def peca(cmd, n):
        fontes = [str((pasta / c["arquivo"]).stat().st_mtime_ns) for c in cs]
        chave = hashlib.sha1(json.dumps([list(map(str, cmd)), fontes]).encode()).hexdigest()[:16]
        alvo = trab / f"{chave}.mp4"
        if not alvo.exists():
            tmp = trab / "parcial.mp4"
            rodar([*cmd, "-frames:v", n, *enc, tmp])
            tmp.replace(alvo)
        pecas.append(alvo)

    def camada(padrao):
        """Quadros PNG transparentes viram um arquivo so: opaco e transparente misturados fazem o ffmpeg perder um quadro."""
        padrao = pasta / padrao
        quadros = sorted(padrao.parent.glob("*.png"))
        if not quadros:
            erro(f"nao achei PNG em {padrao.parent}")
        marca = hashlib.sha1(repr([W, H, fps, [(str(q), q.stat().st_mtime_ns) for q in quadros]]).encode()).hexdigest()[:12]
        alvo = trab / f"camada-{marca}.mkv"
        if not alvo.exists():
            tmp = trab / "camada.mkv"
            rodar(["-framerate", fps, "-i", padrao, "-vf",
                   f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuva420p", "-c:v", "ffv1", tmp])
            tmp.replace(alvo)
        return alvo, len(quadros)

    abre, fecha = round(plano.get("abertura", 0) * fps), round(plano.get("encerramento", 0) * fps)
    for i, c in enumerate(cs):
        info = infos[c["arquivo"]]
        n = c["_n"] - c["_e"] - c["_t"]
        f = cadeia(c, info, c["_e"], n, W, H, fps, plano)
        if i == 0 and abre:
            f += f",fade=in:0:{min(abre, n)}"
        if i == len(cs) - 1 and fecha:
            f += f",fade=out:{max(0, n - fecha)}:{min(fecha, n)}"
        extra, graf, fim = [], f"[0:v]{f}[z0];", 0
        camadas = [(camada(c["sobrepor"]), 0, 0)] if c.get("sobrepor") else []
        if i and cs[i - 1].get("passagem"):  # segunda metade da passagem, no comeco deste trecho
            arq, qtd = camada(cs[i - 1]["passagem"])
            camadas.append(((arq, qtd), qtd // 2, 0))
        if c.get("passagem"):  # primeira metade, no fim deste trecho
            arq, qtd = camada(c["passagem"])
            camadas.append(((arq, qtd // 2), 0, n - qtd // 2))
        for (arq, ate), de, em in camadas:
            extra += ["-i", arq]
            fim += 1
            graf += (f"[{fim}:v]trim=start_frame={de}:end_frame={ate},setpts=PTS-STARTPTS+{em}/{fps}/TB[o{fim}];"
                     f"[z{fim - 1}][o{fim}]overlay=eof_action=pass:format=yuv420[z{fim}];")
        graf += f"[z{fim}]format=yuv420p[v]"
        peca([*entrada(c, c["_e"], n), *extra, "-filter_complex", graf, "-map", "[v]"], n)
        t = c["_t"]
        if t:
            d = cs[i + 1]
            a = cadeia(c, info, c["_n"] - t, t, W, H, fps, plano).replace("[a]", "[a0]").replace("[b]", "[b0]").replace("[f]", "[f0]").replace("[g]", "[g0]")
            b = cadeia(d, infos[d["arquivo"]], 0, t, W, H, fps, plano)
            x = f"[p][q]xfade=transition={c['_x']}:duration={t / fps:.4f}:offset=0"
            if c.get("transicao") == "chicote":
                x += (f",gblur=sigma={W / 90:.1f}:sigmaV=0.1:enable='between(n,1,{t - 2})'"
                      f",gblur=sigma={W / 30:.1f}:sigmaV=0.1:enable='between(n,{t // 4},{t - t // 4 - 1})'")
            peca([*entrada(c, c["_n"] - t, t), *entrada(d, 0, t), "-filter_complex",
                  f"[0:v]{a}[p];[1:v]{b}[q];{x}[v]", "-map", "[v]"], t)
        print(f"  {i + 1}/{len(cs)}", flush=True)

    # som: ambiente de cada trecho no lugar certo + musica opcional
    mus = plano.get("musica")
    ent, fil, marcas, pos = [], [], [], 0
    for c in cs:
        vol = c.get("som", plano.get("som_ambiente", 0 if mus else 1))
        if vol and infos[c["arquivo"]]["audio"]:
            j, vel, dur = len(marcas), c.get("velocidade", 1), c["_n"] / fps
            ent += entrada(c, 0, c["_n"])
            e, s = max(.04, c["_e"] / fps), max(.04, c["_t"] / fps)
            tempo, v = "", vel
            while v < .5:
                tempo, v = tempo + "atempo=0.5,", v / .5
            fil.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,{tempo}atempo={v},atrim=0:{dur:.4f},"
                       f"afade=t=in:d={e:.3f},afade=t=out:st={dur - s:.4f}:d={s:.3f},volume={vol},"
                       f"adelay={round(pos / fps * 1000)}:all=1[s{j}]")
            marcas.append(f"[s{j}]")
        pos += c["_n"] - c["_t"]
    if mus:
        j = len(marcas)
        ent += ["-ss", mus.get("inicio", 0), "-i", pasta / mus["arquivo"]]
        fil.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.4f},"
                   + (f"afade=t=in:d={mus['entrada']}," if mus.get("entrada") else "")
                   + f"afade=t=out:st={max(0, total - 2):.3f}:d=2,volume={mus.get('volume', 1)}[s{j}]")
        marcas.append(f"[s{j}]")
    som = trab / "som.m4a"
    if marcas:
        fil.append(f"{''.join(marcas)}amix={len(marcas)}:normalize=0:duration=longest,apad,atrim=0:{total:.4f},"
                   "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[m]")
        rodar([*ent, "-filter_complex", ";".join(fil), "-map", "[m]", "-c:a", "aac", "-b:a", "256k", som])
    else:
        rodar(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{total:.4f}", "-c:a", "aac", som])

    lista = trab / "lista.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in pecas), encoding="utf-8")
    rodar(["-f", "concat", "-i", lista, "-i", som, "-map", "0:v", "-map", "1:a", "-c", "copy",
           "-movflags", "+faststart", saida])
    f = ficha(saida)
    print(f"pronto: {saida} {f['largura']}x{f['altura']} {f['duracao']}s {saida.stat().st_size / 1e6:.0f}MB")


if __name__ == "__main__":
    main()
