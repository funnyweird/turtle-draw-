import rclpy
from rclpy.node import Node
from turtlesim.srv import TeleportAbsolute
import numpy as np

class TurtleDrawNode(Node):
    def __init__(self):
        super().__init__('turtle_draw_node')

        # Carrega os pontos salvos pela pipeline de visão computacional
        self.pontos = np.load('/home/superidol/turtle_draw/pontos_turtle.npy')
        self.indice_atual = 0

        # Client para teletransportar a tartaruga direto para cada ponto
        self.teleport_client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')

        # Espera o serviço de teleporte estar disponível
        self.get_logger().info('Aguardando turtlesim...')
        self.teleport_client.wait_for_service()
        self.get_logger().info(f'Pronto! Desenhando {len(self.pontos)} pontos...')

        # Timer: a cada 0.05 segundos move a tartaruga pro próximo ponto
        self.timer = self.create_timer(0.05, self.mover)

    def mover(self):
        # Se já visitou todos os pontos, para
        if self.indice_atual >= len(self.pontos):
            self.get_logger().info('Desenho concluído!')
            self.timer.cancel()
            return

        # Pega as coordenadas do ponto atual
        x, y = self.pontos[self.indice_atual]
        self.indice_atual += 1

        # Manda a tartaruga ir para esse ponto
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