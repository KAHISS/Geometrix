# Gerador de imagens de formas

Gera imagens JPG de 480 x 480 pixels com contorno preto, posicao e angulo
aleatorios. O icosaedro e representado como uma estrutura wireframe 3D projetada
em 2D. Todas as imagens ficam juntas em `imagens_formas/`; o prefixo do arquivo
identifica a forma.

## Uso

```bash
uv run main.py <quantidade> --tamanho-min <pixels> --tamanho-max <pixels> \
	--borda-min <pixels> --borda-max <pixels>
```

Por exemplo, para gerar 20 imagens de cada forma, com tamanho de 100 a 300
pixels e borda de 2 a 12 pixels, cada uma com preenchimento aleatorio:

```bash
uv run main.py 20 --tamanho-min 100 --tamanho-max 300 \
	--borda-min 2 --borda-max 12
```

Sao geradas 200 imagens no total, com os prefixos `triangulo`, `quadrado`,
`circulo`, `retangulo`, `losango`, `hexagono`, `icosaedro`, `decagono`,
`undecagono` e `pentagono`.

O tamanho indica a maior dimensao da forma, em pixels. A cada imagem, tamanho e
espessura sao sorteados dentro das faixas informadas. O limite maximo de tamanho
somado ao limite maximo da borda e a margem de 2 pixels nao pode ultrapassar os
480 pixels da imagem.

O arquivo `imagens.csv`, criado na raiz do projeto, registra cada imagem nas
colunas `arquivo` e `forma`.

Todos os limites devem ser inteiros maiores que zero. Cada imagem recebe uma cor
de preenchimento aleatoria de uma paleta vibrante.
