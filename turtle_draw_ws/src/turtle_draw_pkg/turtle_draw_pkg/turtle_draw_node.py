import os
from pathlib import Path

import numpy as np
import rclpy
from rclpy.node import Node
from turtlesim.srv import TeleportAbsolute


def _repo_root():
    env = os.environ.get('TURTLE_DRAW_REPO')
    if env:
        return Path(env).resolve()
    for parent in [Path.cwd(), *Path.cwd().parents]:
        if (parent / 'data' / 'raw').is_dir():
            return parent.resolve()
    return (Path.home() / 'turtle_draw_repo').resolve()


def _pontos_path():
    return _repo_root() / 'data' / 'processed' / 'pontos_turtle.npy'


class TurtleDrawNode(Node):
    def __init__(self):
        super().__init__('turtle_draw_node')

        pontos_path = _pontos_path()
        if not pontos_path.is_file():
            raise FileNotFoundError(
                f'Arquivo não encontrado: {pontos_path}. '
                'Execute src/processar_imagem.py antes de rodar o nó.'
            )

        # carrega os pontos salvos pela pipeline de visão computacional
        self.pontos = np.load(pontos_path)
        self.indice_atual = 0

        # client para teletransportar a tartaruga direto para cada ponto
        self.teleport_client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')

        # espera o serviço de teleporte estar disponível
        self.get_logger().info('Aguardando turtlesim...')
        self.teleport_client.wait_for_service()
        self.get_logger().info(f'Pronto! Desenhando {len(self.pontos)} pontos...')

        # a cada 0.05 segundos move a tartaruga pro próximo ponto
        self.timer = self.create_timer(0.05, self.mover)

    def mover(self):
        # se já visitou todos os pontos, para
        if self.indice_atual >= len(self.pontos):
            self.get_logger().info('Desenho concluído!')
            self.timer.cancel()
            return

        # pega as coordenadas do ponto atual
        x, y = self.pontos[self.indice_atual]
        self.indice_atual += 1

        # manda a tartaruga ir para esse ponto
        req = TeleportAbsolute.Request()
        req.x = float(x)
        req.y = float(y)
        req.theta = 0.0
        self.teleport_client.call_async(req)

def main(args=None):
    rclpy.init(args=args)
    node = TurtleDrawNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()