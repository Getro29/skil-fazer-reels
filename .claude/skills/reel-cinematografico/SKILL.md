---
name: reel-cinematografico
description: Junta vários vídeos de um evento (chá de bebê, chá revelação, aniversário, batizado, casamento, viagem) em um único reel cinematográfico para Instagram (até 2 minutos; em casamento e viagem, a duração segue a música), em 2K ou 4K, com cor de cinema, transições feitas com a própria arte da festa (personagem, estampa, cores) e sem legendas. Use quando pedirem reel, vídeo cinematográfico, "junta esses vídeos" ou edição de filmagens de evento.
---

# Reel cinematográfico

Regras fixas do dono da skill:
- Um vídeo só, de no máximo 2 minutos. Exceção: em **casamento e viagem** a duração segue a música, então peça a música antes de montar o plano e meça com `ffprobe`. Se faltar material bom para a música inteira, avise e proponha um trecho dela, terminando em um fim de frase.
- Não é preciso usar todos os vídeos: fica o que é bom.
- Saída em 2K ou 4K. Só sai menor se os originais já forem menores.
- Sem legendas e sem texto na tela, exceto título e nome na abertura quando a pessoa quiser.
- Quando algo ficaria melhor em outra ferramenta (3D, como o Blender, ou geração de vídeo por IA), avise antes de fazer: diga qual ferramenta, o que melhora e qual é a alternativa daqui. O dono pretende assinar o Kling AI; até ele confirmar, não conte com ele.

## Passos

1. **Analisar.** `python scripts/analisar.py PASTA SAIDA` gera `fichas.json` e uma folha de quadros por vídeo, com o tempo em segundos. Olhe todas as folhas.
2. **Escolher.** Anote os melhores momentos de cada vídeo: gente emocionada, reações, detalhes (decoração, mesa, presentes, mãos), planos abertos do lugar. Descarte tremido, desfocado, dedo na lente e momentos constrangedores. Na dúvida sobre um trecho, extraia quadros mais próximos com ffmpeg.
3. **Contar a história** e escrever o `plano.json`. Leia `referencias/ritmo-e-cor.md` antes. Se for festa com decoração, leia também `referencias/elementos-da-festa.md` e proponha usar o personagem, a estampa e as cores da festa na abertura e em uma transição.
4. **Rascunho.** `python scripts/montar.py plano.json saida.mp4 --rascunho` (rápido, 540p). Tire uma folha de quadros do rascunho, confira cortes, rostos no enquadramento e pele, e mostre à pessoa.
5. **Final** só depois da aprovação do rascunho: o mesmo comando sem `--rascunho`. Se parar no meio, rode de novo: ele continua de onde parou.

Precisa de `ffmpeg` e `ffprobe` (ou das variáveis `FFMPEG` e `FFPROBE` com o caminho) e Python 3. Os vídeos das pessoas nunca vão para o git.

## plano.json

```json
{
  "pasta": "videos",
  "formato": "9:16",
  "fps": 30,
  "cor": 0.6,
  "abertura": 0.8,
  "encerramento": 1.2,
  "musica": {"arquivo": "musica.mp3", "inicio": 12.5, "volume": 1},
  "som_ambiente": 0.15,
  "trechos": [
    {"arquivo": "a.mov", "inicio": 3.2, "duracao": 3, "zoom": 0.05, "transicao": "dissolver"},
    {"arquivo": "b.mov", "inicio": 10, "duracao": 1.2, "foco": [0.4, 0.5], "velocidade": 0.5}
  ]
}
```

Só `trechos` é obrigatório. Em cada trecho:
- `inicio`: segundo no original. `duracao`: segundos **no reel** (a 0.5x, usa metade disso do original).
- `velocidade`: 0.5 = câmera lenta. Só fica lisa se o original tiver 60 fps.
- `zoom`: 0.03 a 0.06 aproxima devagar; negativo afasta.
- `foco`: [x, y] de 0 a 1, para onde o corte vertical olha quando o original é horizontal.
- `encaixe`: `"inteiro"` mostra o quadro todo sobre fundo desfocado. Só quando cortar perderia alguém.
- `luz` (1 = normal, 1.1 clareia), `calor` (-1 a 1), `cor` (0 a 1): igualam um trecho aos vizinhos.
- `som`: volume do som original daquele trecho, por exemplo uma risada ou o momento da revelação.
- `transicao` para o próximo: `corte` (padrão), `dissolver`, `escuro`, `claro`, `chicote`. `transicao_dur` muda a duração.

`limite` (segundos, padrão 120): em casamento e viagem, ponha a duração da música.

`resolucao` (1080, 1440 ou 2160, lado menor) força o tamanho; sem ela, segue o melhor original usado. `limpeza` (ligada por padrão) tira ruído leve e dá nitidez. `grao` imita película, de 0 a 6; o padrão é 0 porque parece defeito em vídeo de celular.

O rascunho 540p serve para conferir cortes. Para a pessoa julgar a imagem, gere com `resolucao` 1080 e sem `--rascunho`.

## Música

Sem arquivo de música, entregue com o som ambiente e avise que a música pode ser posta no próprio Instagram. Não baixe música protegida. Com arquivo, posicione os cortes nas batidas. Se a música começar no meio, use `"entrada": 1.5` (segundos) para ela surgir aos poucos.

## Abertura animada (opcional)

`modelos/abertura-ursinho/` traz um ursinho em PNG transparente e um cartão com título e nome que se abre em círculo e revela o primeiro vídeo. Só use texto na abertura se a pessoa quiser. Para outro tema, veja `referencias/elementos-da-festa.md`.

1. Veja onde está o objeto principal no primeiro quadro do vídeo (fração da tela) e gere os quadros:
   `node gerar.mjs PASTA 2 24 "nome=Fulano&x=.55&y=.36&giro=12"` (Node 22+ e Chrome; variável `CHROME` para outro caminho).
2. No primeiro trecho do plano use `"sobrepor": "PASTA/%04d.png"` e `"atraso": 2.6`, que segura o primeiro quadro enquanto o cartão cobre a tela. A `duracao` inclui o atraso.
3. `x`, `y` e `giro` levam o desenho até cobrir o objeto real, para a troca parecer uma transformação. Confira quadro a quadro: desalinhado vira fantasma, e quadro vazio vira piscada.

### Passagem divertida (tecido xadrez e ursinho)

`node gerar.mjs PASTA2 2 24 "" passagem.html` gera 28 quadros. No trecho que sai, use `"passagem": "PASTA2/%04d.png"`: o tecido cobre a tela e o corte acontece escondido no meio. Use uma vez, no ponto mais alegre, em trechos de pelo menos 1,5 s; repetida, perde a graça.

Evite dois trechos seguidos do mesmo objeto com enquadramento parecido: parece um pulo, não um corte.
