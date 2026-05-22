# Turtle Draw — Visão Computacional com ROS 2

Ponderada da disciplina **Robótica e Visão Computacional**.
Pipeline completa de visão computacional implementada do zero para extrair contornos de uma imagem e controlar a tartaruga do Turtlesim para desenhá-los.

## Pré-requisitos

- Ubuntu 22.04 (ou WSL2)
- ROS 2 Humble
- Python 3.10+

```bash
pip install numpy matplotlib opencv-python --break-system-packages
```

## Como Executar

### 1. Processar a imagem
```bash
cd ~/turtle_draw
python3 processar_imagem.py
```

### 2. Abrir o Turtlesim
```bash
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node
```

### 3. Compilar o pacote ROS 2
```bash
cd ~/turtle_draw_ws
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

### 4. Rodar o nó de desenho
```bash
ros2 run turtle_draw_pkg turtle_draw_node
```
