# Turtle Draw — Visão Computacional com ROS 2

Ponderada da disciplina **Robótica e Visão Computacional**.

Documentação técnica completa: [docs/documentacao_turtle_draw.md](docs/documentacao_turtle_draw.md).

Pipeline de visão computacional implementada do zero para extrair contornos de uma imagem e controlar a tartaruga do Turtlesim para desenhá-los.

**Demonstração em vídeo:** [https://youtu.be/o-o84pjfiTo](https://youtu.be/o-o84pjfiTo)

## Estrutura do projeto

```
turtle_draw_repo/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   └── documentacao_turtle_draw.md
├── data/
│   ├── raw/
│   │   └── dog.jpg              # Entrada (versionada)
│   └── processed/               # Saídas do script (ignoradas pelo Git)
├── src/
│   └── processar_imagem.py      # Caminhos relativos ao repositório
└── turtle_draw_ws/
    └── src/turtle_draw_pkg/     # Pacote ROS 2
```

## Pré-requisitos

- Ubuntu 22.04 (ou WSL2)
- ROS 2 Humble
- Python 3.10+

```bash
pip install numpy matplotlib opencv-python --break-system-packages
```

Se o repositório estiver em outro caminho:

```bash
export TURTLE_DRAW_REPO=~/caminho/para/turtle_draw_repo
```

## Como executar

### 1. Processar a imagem

```bash
cd ~/turtle_draw_repo
python3 src/processar_imagem.py
```

Gera `data/processed/pontos_turtle.npy` e `data/processed/resultado_cinza.png`.

### 2. Abrir o Turtlesim

```bash
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node
```

### 3. Compilar o pacote ROS 2

```bash
cd ~/turtle_draw_repo/turtle_draw_ws
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

### 4. Rodar o nó de desenho

```bash
ros2 run turtle_draw_pkg turtle_draw_node
```

O nó lê `data/processed/pontos_turtle.npy` (detecta o repositório automaticamente ou usa `TURTLE_DRAW_REPO`).
