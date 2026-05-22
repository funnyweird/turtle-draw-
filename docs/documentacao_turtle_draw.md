# Turtle Draw — Documentação Técnica

**Visão Computacional** · Ponderada Individual

## 1. Pré-processamento da Imagem

A primeira etapa consiste em converter a imagem colorida (RGB) para escala de cinza. A conversão foi feita manualmente separando os canais R, G e B como arrays NumPy e aplicando a fórmula ponderada **Y = 0,299·R + 0,587·G + 0,114·B**, que reflete a sensibilidade do olho humano a cada cor. O canal verde recebe o maior peso porque o olho humano é mais sensível a ele.

Em seguida, foi aplicado um filtro Gaussiano **5×5** (σ=1,0) para suavizar a imagem e reduzir ruídos antes da detecção de bordas. O filtro é implementado como uma convolução: o kernel gaussiano (uma matriz com pesos maiores no centro, seguindo uma curva em sino) é deslizado sobre cada pixel da imagem, calculando uma média ponderada da vizinhança. Isso atenua variações bruscas causadas por ruído e melhora a qualidade das bordas detectadas.

## 2. Detecção de Bordas — Operador Sobel

O operador de Sobel foi escolhido por ser um método clássico e eficiente para detecção de bordas baseado em gradiente. Ele usa dois kernels **3×3** — Gx (horizontal) e Gy (vertical) — para calcular a variação de intensidade em cada direção. A magnitude final do gradiente é obtida por **|G| = √(Gx² + Gy²)**, que indica onde há transições bruscas de intensidade, ou seja, bordas.

O resultado foi normalizado para [0, 255] e então binarizado com limiar de **30**: pixels acima do limiar tornam-se brancos (borda) e os demais tornam-se pretos. O valor 30 foi escolhido empiricamente para capturar as bordas principais do cachorro sem incluir muito ruído de fundo.

## 3. Planejamento de Caminho

Os pixels brancos do mapa de bordas foram extraídos com `np.argwhere`, gerando uma lista de coordenadas (linha, coluna). Para limitar o tempo de execução, foi feita uma subamostragem para no máximo **500 pontos**.

As coordenadas foram mapeadas para o espaço do Turtlesim (0–10) dividindo coluna e linha pelas dimensões da imagem. O eixo Y foi invertido pois em imagens o eixo cresce para baixo, enquanto no Turtlesim cresce para cima.

Para garantir que a tartaruga percorresse os pontos em sequência coerente (sem riscar a tela com linhas aleatórias), foi implementado o **algoritmo do vizinho mais próximo**: a partir do primeiro ponto, o próximo escolhido é sempre o ponto mais próximo ainda não visitado. Isso produz um percurso muito mais contínuo e visualmente reconhecível.

## 4. Controle ROS 2

Foi criado o pacote `turtle_draw_pkg` com um nó Python chamado `turtle_draw_node`. O nó carrega os pontos salvos em `data/processed/pontos_turtle.npy` e usa o serviço **TeleportAbsolute** do Turtlesim para mover a tartaruga a cada coordenada, com um timer de **50 ms** entre cada ponto. A escolha pelo TeleportAbsolute (em vez de publicar velocidades) simplifica o controle de posição, pois permite mover diretamente para qualquer coordenada sem precisar calcular trajetória.

## 5. Dificuldades Encontradas

### Ambiente — ROS 2 só funciona no WSL

A primeira dificuldade foi tentar rodar o ROS 2 diretamente no PowerShell do Windows, onde o comando `ros2` não era reconhecido. A solução foi sempre entrar primeiro no ambiente WSL (Windows Subsystem for Linux) com Ubuntu antes de usar qualquer comando ROS.

### Dependências quebradas no WSL

O pip não estava instalado no WSL. Ao tentar instalar com apt, apareceu um erro de dpkg interrompido que bloqueava tudo. Foi necessário rodar `sudo dpkg --configure -a` para corrigir antes de prosseguir. Adicionalmente, houve um erro de rede IPv6 durante o apt que exigiu o uso da flag `--fix-missing` para contornar.

### Incompatibilidade do NumPy 2.x com Matplotlib

Após instalar as dependências, o script de visualização lançava erros de atributo relacionados ao NumPy. A causa era que o NumPy 2.x quebrou compatibilidade com versões antigas do Matplotlib. A solução foi fazer downgrade:

```bash
pip3 install 'numpy<2' --break-system-packages
```

### Erros de indentação no editor nano

Ao tentar editar os scripts pelo terminal usando nano, houve mistura de tabs e espaços causando `SyntaxError` de indentação. Python é sensível a isso. A solução foi migrar para o VS Code, que facilita a visualização e a edição correta da indentação.

### Vários erros de código durante o desenvolvimento

Durante a escrita do script de processamento, surgiram vários erros típicos de quem está aprendendo: parêntese não fechado em `plt.figure()` causando `SyntaxError`, typo digitando `lt.savefig` em vez de `plt.savefig`, uso da variável `pontos_turtle` antes de ela ter sido criada (`NameError`), e subplots com índices inconsistentes. Cada erro foi identificado pela mensagem de exceção e corrigido.

### Tartaruga desenhando linhas horizontais

O primeiro resultado no Turtlesim mostrou a tartaruga riscando linhas horizontais em vez de um contorno reconhecível. O problema estava na ordem dos pontos: `np.argwhere` retorna os pixels linha por linha (ordem row-major), então a tartaruga saltava de uma extremidade à outra a cada linha da imagem. A solução foi implementar o algoritmo do vizinho mais próximo para reordenar os pontos antes de enviá-los ao ROS 2.

### Conflito de salvamento no VS Code

Em alguns momentos, o VS Code alertava que o arquivo no disco era mais novo que a versão editada, causando confusão sobre qual versão estava sendo executada. Isso resultou em rodar versões antigas do código sem as últimas correções. A solução foi sempre confirmar o salvamento com Ctrl+S e reconstruir o pacote com `colcon build` antes de testar.
