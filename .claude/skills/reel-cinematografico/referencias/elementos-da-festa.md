# Usar a arte da festa no vídeo

Vale para aniversário, chá de bebê ou de fraldas, chá revelação, batizado e casamento. A ideia: tirar personagem, estampa, cores e letra da própria decoração e usar na abertura, em uma transição e no final. O reel passa a parecer feito para aquela festa, e não um modelo pronto.

## 1. Garimpar

Nas folhas de quadros (ou numa foto que a pessoa mandar do painel ou convite), anote:

| O que procurar | Vira |
|---|---|
| Personagem ou símbolo do painel (ursinho, coroa, dinossauro) | Protagonista da abertura e da transição |
| Estampa (xadrez, poá, listras, floral) | Tecido que cobre a tela, faixas do cartão |
| Cores da festa (3 ou 4, tiradas da imagem) | Fundo, letras, balões |
| Letra do painel | Fonte parecida e de uso livre para título e nome |
| Objeto real igual ao desenho (pelúcia, bolo, topo) | Destino da transformação desenho → real |
| Quadro ou placa com o nome | Última cena |

Confirme com a pessoa a grafia do nome, a idade e o tema. Nunca adivinhe.

## 2. Redesenhar

O recorte de uma foto é pequeno demais para 4K. Redesenhe em SVG e exporte PNG transparente com pelo menos 1600 px, com contorno claro de adesivo. Mostre à pessoa: é parecido, não idêntico. Entregue o PNG também, porque serve para convite, story e lembrancinha.
Personagem famoso (filme, desenho, jogo) não se redesenha: use a estampa, as cores, os balões e a forma geral do tema.

## 3. Onde usar

- **Abertura (3 a 4 s):** o personagem surge, título e nome são escritos, o cartão se abre e o desenho vira o objeto real.
- **Uma passagem no pico da alegria:** a estampa varre a tela com o personagem pulando, e o corte fica escondido. Funciona melhor entre a ação engraçada e a reação dela.
- **Final:** o nome na decoração real, fechando o que a abertura começou.

O resto continua em corte seco e poucas fusões. Nada de desenho sobre momento de emoção (oração, choro, canto, revelação). Texto só na abertura, e só se a pessoa quiser.

## 4. Ideias por festa

| Festa | Abertura | Passagem |
|---|---|---|
| Chá de bebê ou de fraldas | Bichinho do painel vira a pelúcia | Tecido da toalha com o bichinho |
| Chá revelação | Dois balões, rosa e azul, com "?" | Fumaça ou confete **nas duas cores** antes da revelação; só na cor certa depois |
| Aniversário infantil | Número da idade vira a vela ou o topo do bolo | Balões ou confete cobrem a tela no parabéns |
| Aniversário adulto | Nome e idade na cor da festa | Brinde ou confete dourado |
| Batizado | Pomba ou ramo em traço fino | Véu branco leve |
| Casamento | Monograma do convite | Floral do convite ou véu |

No chá revelação, a cor certa não pode aparecer antes da hora: confira abertura, capa, cartão e passagem. Segure 1 a 2 s antes do estouro e deixe a reação dos pais inteira, com o som original.

## 5. Ordem que funcionou

Abertura → decoração → convidados → momento especial → brincadeiras com a passagem → emoção maior → mesa e comida → nome. Depois da emoção, não volte para a brincadeira. Inclua comida e gente à mesa: sentem falta. Evite destacar crianças sem o ok dos pais, e pergunte antes de tratar foto antiga ou de bebê como sendo da pessoa homenageada.

Se alguém canta no vídeo e a música é a mesma, ache por comparação de notas o ponto da gravação, alinhe a cena a ele e peça à pessoa que confira a boca. Para alongar o reel sem perder a sincronia, acrescente cenas depois do canto.

## 6. Como montar

Copie `modelos/abertura-ursinho/` para `modelos/abertura-TEMA/` e troque:
- `ursinho.svg` e `ursinho.png` pelo personagem novo;
- em `abertura.html`: cores do cartão, estampa `.xadrez`, balões (lista `B`) e fonte;
- em `passagem.html`: o `pattern` da estampa e a cor da borda.

Mantenha os tempos e o `gerar.mjs`. As opções do plano (`sobrepor`, `atraso`, `passagem`) estão no SKILL.md. Confira as transições quadro a quadro antes de mostrar. Guarde o tema novo na skill, sem nome, foto ou vídeo de ninguém.
