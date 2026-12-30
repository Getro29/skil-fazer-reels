---
name: reel-movimentos-camera
description: Cria reels de propaganda animados por código (1080x1920 ou 4K) com oito movimentos de câmera de cinema - macro, explosão, órbita, chicote, metamorfose, raio-x, túnel e batida - mais trilha própria sincronizada. Use para propaganda, vídeo de produto, site, aplicativo, cardápio, logo ou portfólio, e quando pedirem "vídeo dinâmico", "movimento de câmera", "motion" ou "vídeo que prende". Para juntar filmagens de festa ou evento, use reel-cinematografico.
---

# Reel com movimentos de câmera

Transforma telas, fotos, logos e PDFs em um reel onde a câmera entra, gira e atravessa as coisas. Tudo é HTML desenhado quadro a quadro, com texto nítido e na fonte da marca.

## Antes de animar

1. **Veja todo o material** em folhas de quadros e páginas. Se a marca tiver uma skill de identidade, leia e siga: cores, letras e voz vêm dela, não daqui.
2. **Escolha um condutor:** um objeto que atravessa o vídeo (o site, o lanche, a logo). É ele que a câmera filma.
3. **Escreva o roteiro numa tabela** com tempo, frase, imagem e movimento. Cada cena tem uma ideia só.
4. **Não invente:** número, resultado, prazo ou depoimento só com fonte da pessoa. O que a tela do cliente mostra pode ser dito.

## Roteiro que prende

- **Gancho (0 a 3 s):** uma pergunta ou problema que se entende sem pensar, já inteiro no primeiro quadro. Teste: alguém de fora entende em 2 segundos? "Seu negócio ainda não tem site?" funciona; uma história que precisa ser deduzida, não.
- **Meio:** a cada 2 a 4 s muda o enquadramento ou o movimento. Contagem ("3 passos") ajuda a segurar.
- **Final (4 a 5 s):** um pedido só ("Manda 'site' no direct") e o @.
- **Texto:** até 6 palavras por cena, uma frase por vez, letra a partir de 130 px. Evite subtítulo: se é importante, vira cena.
- **Tempo de leitura:** 1 s + 0,35 s por palavra, no mínimo. O renderizador avisa quando falta.
- De 25 a 50 s. Fale a língua do cliente final, sem frase de agência.

## Os oito movimentos

| Movimento | O que faz | Use para |
|---|---|---|
| `macro` | A câmera chega perto de um ponto | Botão, detalhe, textura |
| `explosao` | As camadas se separam no ar | Mostrar do que é feito |
| `orbita` | A câmera gira em volta | Apresentar o produto |
| `chicote` | Troca borrada e rápida | Vários exemplos seguidos |
| `metamorfose` | Uma forma derrete e vira outra | Ideia → logo, logo → logo |
| `raiox` | Uma luz passa e revela outra versão | Rascunho → pronto, fora → dentro |
| `tunel` | Atravessa um vão e sai em outra cena | Virada da história |
| `batida` | O objeto pulsa com a música | Ênfase e chamada final |

Escolha de 3 a 5 por vídeo. Todos juntos viram demonstração de efeito. Um movimento por cena, e depois de um forte (túnel, chicote, explosão) vem um calmo. Se o mesmo objeto aparece em duas cenas seguidas, ele termina uma e começa a outra na mesma posição; senão a transição parece defeito. O movimento precisa explicar algo; se é só enfeite, corte. Não copie o visual da referência que a pessoa mandar: traga a técnica para a marca dela.

## Montar

Copie `modelo/` para uma pasta de trabalho fora do git e edite `index.html`: as cores em `:root`, as fontes, as cenas e a lista `CENAS`. O modelo é uma marca inventada que usa os oito movimentos, com cada chamada comentada; não entregue nada dele.

```bash
node scripts/renderizar.cjs PASTA --prova          # folha de quadros + avisos de leitura
python scripts/trilha.py PASTA                     # trilha.wav na batida dos cortes
node scripts/renderizar.cjs PASTA --video          # PASTA/reel.mp4 em 1080x1920
node scripts/renderizar.cjs PASTA --video --4k     # só depois da aprovação
```

Precisa de Node com Playwright, Python com `numpy` e `scipy`, e `ffmpeg` (ou `FFMPEG=caminho`). Se o render parar, rode de novo: continua de onde parou. Mudou o HTML? Use `--limpo`.

- **Cortes na batida:** a 120 bpm, use tempos múltiplos de 0,5 s.
- **Vídeo dentro da cena:** extraia quadros em JPG e use `<img data-quadros="f/site" data-de="1" data-ate="120">`; o motor troca no ritmo da cena.
- **Área segura:** nada importante nos 200 px do topo, nos 340 px de baixo e nos 120 px da direita de baixo, que o Instagram cobre.
- **Música:** a trilha é composta aqui, sem direitos de terceiros. Se a pessoa mandar uma música ou narração, salve como `trilha.wav` e ajuste os tempos a ela. Não baixe música protegida.

## Conferir e entregar

1. Leia **todos** os avisos e olhe a folha de prova inteira: texto cortado, sobreposto ou sobre o celular, elemento sumido, meio de transição feio.
2. Depois do vídeo pronto, olhe a folha do arquivo final e confira duração, tela preta e volume (perto de -14 LUFS).
3. Mande **só em 1080p**. O 4K sai depois da aprovação.
4. Diga que o som foi medido, não ouvido, e peça para a pessoa ouvir. Lembre de confirmar a autorização dos clientes que aparecem.

Material de clientes nunca vai para o git.
