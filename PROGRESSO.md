# Progresso e aprendizados

Atualizado em 31/12/2026. Este repositório é público: aqui não entram nomes de pessoas, fotos, vídeos nem músicas. Os detalhes de cada trabalho ficam no Drive de quem pediu.

## Onde cada coisa parou

| Trabalho | Situação |
|---|---|
| Skill `reel-cinematografico` (juntar filmagens de festa) | Pronta e usada em um chá de bebê |
| Skill `reel-movimentos-camera` (propaganda animada) | Pronta. Falta refazer o som |
| Retrospectiva anual para projetor (16:9) | Entregue. Ainda não virou skill |
| Reel de propaganda da Lumera | Pausado na versão 2 (48 s), aguardando aprovação |

## Como retomar a retrospectiva em um chat novo

No Drive de quem pediu, dentro da pasta da retrospectiva, a pasta "Material para editar" tem o pacote `material.zip` dividido em partes numeradas. Baixar todas com o conector, juntar na ordem (`cat material.zip.* > material.zip`), descompactar e seguir o `LEIA-ME.md`. O `restaurar.py` baixa as fotos e os vídeos originais; o `vid/roteiro.py` é onde se muda foto, nome e tempo. O pacote antigo, "Pacote dos projetos", serve só para o reel da Lumera.

## Próximos passos

1. **Som da `reel-movimentos-camera`:** a trilha gerada por código foi reprovada pelos "apitos" (sinos e notas agudas) e pelo clima de "música de elevador" (acordes de fundo). O que fazer está no `SKILL.md` dela.
2. **Reel da Lumera, versão 3:** usar os movimentos de câmera e trocar a trilha. O começo da primeira versão não ficou claro e havia momentos com texto demais. Só gerar 4K depois da versão final aprovada.
3. **Se houver outra retrospectiva:** transformar o método abaixo em skill. O código está no pacote do projeto, no Drive.

## Retrospectiva para projetor: o que funcionou

**Roteiro**
- Primeiro organizar tudo por mês em cópias, sem mexer nos originais, e conferir com a lista de eventos da pessoa.
- Uma música de cerca de 4 minutos comporta umas 80 cenas de 2,5 s. Uma primeira versão de 8 minutos era longa demais.
- O nome do mês fica em uma etiqueta fixa no topo. Uma tela só para cada mês cansa e gasta tempo.
- Depois dos meses, seções por tema (famílias, projetos, líderes) e um bloco final para o que não tem data.
- Homenagem a quem faleceu: retrato em preto e branco, nome, um versículo e 13 s para cada pessoa. Dez segundos ficaram curtos.

**Imagem**
- 1920×1080, fotos grandes. Vídeo pequeno no meio da tela não funciona no projetor.
- Foto deitada em tela cheia; em pé, em dupla ou trio; misturadas, na mesma altura e inteiras.
- Legenda grande. Quando há duas pessoas ou famílias, um nome embaixo de cada foto.
- Vídeo de iPhone: não aplicar conversão de HDR sem comparar antes. A cor ficou saturada demais, e sem conversão ficou natural.
- Recorte de pessoa: alargar um pouco a máscara e olhar de perto, para não sobrar contorno branco.

**Música**
- Medir as batidas e cortar em cima delas. Ao mudar uma cena, manter a soma de batidas para o resto não sair do lugar.
- Na troca de música, baixar a primeira por uns 5 s e entrar com a segunda junto da homenagem.

**Montagem**
- Roteiro em um arquivo de dados, separado do motor que desenha os quadros. Trocar foto, nome ou tempo é mudar uma linha.
- Renderizar em 4 partes ao mesmo tempo e, nas correções, refazer só as partes que mudaram e juntar de novo.
- Compressão com teto de 6 Mb/s: cerca de 100 MB para 4 min 20 s.

## Edição de vídeo: aprendizados técnicos

**Antes de editar**
- Listar duração, tamanho, rotação e quadros por segundo de cada arquivo. Ver uma folha de imagens de cada vídeo antes de escolher trechos.
- Fechar o roteiro com a pessoa antes de gerar: ordem, tempo total, música, textos.
- Pedir o arquivo da música. Link de vídeo não serve como fonte de áudio.

**Ritmo**
- Achar as batidas da música e fazer cada corte cair em uma delas. Em 98 BPM, 4 batidas dão cerca de 2,5 s, bom para uma foto com legenda curta.
- Texto precisa de tempo para ler: legenda curta 2,5 s; homenagem com versículo 13 s; evitar várias telas de texto seguidas.
- Entradas e saídas suaves: fusão de 12 quadros entre cenas comuns e de 36 nas homenagens e no final.

**Movimento em foto parada**
- Zoom lento de 6 a 7% durante a cena, alternando aproximar e afastar.
- Preparar a foto só um pouco maior que o quadro e mover em posição fracionada, para não tremer.
- Fotos em grupo entram uma depois da outra, com 9 quadros de diferença.
- Escolher o ponto de corte vertical de cada foto: o padrão a 38% da altura protege os rostos, mas conferir uma por uma.

**Vídeos dentro da montagem**
- Trecho curto demais: desacelerar para preencher a cena, em vez de congelar.
- Vídeo em pé em tela deitada: usar em quadro grande ou ao lado de outra foto, nunca pequeno no centro.

**Cor**
- Marcar o vídeo final como BT.709. Sem isso, a cor muda de um aparelho para outro.
- Material de iPhone: comparar com e sem conversão antes de decidir.

**Som**
- Duas músicas: a primeira abaixa em 4,7 s e a segunda entra perto do fim dessa descida. Limitar o pico para não estourar.
- Se o tempo de uma cena final mudar, ajustar também a duração e a saída da música.
- Sincronizar letra ou canto pelo trecho certo da gravação original: a batida pode bater e o trecho da letra estar errado.

**Exportação**
- H.264, 30 quadros por segundo, áudio AAC 320 kb/s e início rápido (`+faststart`) tocam em praticamente qualquer computador.
- Dividir em partes que começam em cenas inteiras permite refazer só o que mudou. A fusão usa a cena anterior e a seguinte: se uma vizinha mudou, refazer as duas.
- Arquivo grande demais para a nuvem: dividir em partes, conferir que a soma é idêntica ao original e guardar uma cópia leve para assistir.

## Regras que valem para todo trabalho

- **Nunca adivinhar quem está na foto.** Um casal foi legendado por eliminação e estava errado. Se o nome não veio da pessoa, perguntar ou deixar sem legenda.
- Entregar rascunho leve primeiro e só gerar 4K com o vídeo aprovado.
- Não trocar um texto que a pessoa já aprovou sem perguntar.
- O som é medido, não ouvido: sempre pedir que a pessoa ouça antes de usar.
- Conferir antes de entregar: um quadro de cada cena em uma folha, as cenas alteradas em tamanho grande, duração, resolução e leitura completa do arquivo.
- Em evento, testar no equipamento do local, com o arquivo copiado no computador e uma cópia de reserva.
- Fotos, vídeos e músicas nunca vão para o git. Originais só para leitura.

## Limites encontrados

- O conector do Google Drive só aceita arquivos pequenos (cerca de 7 MB). Vídeo final: a pessoa baixa e envia ao Drive, ou ele vai dividido em partes.
- O computador da pessoa pode ficar inacessível quando a sessão troca de máquina. Não contar com ele para guardar o resultado.
- O ambiente na nuvem é temporário: o que não está no git, no Drive ou baixado se perde.
