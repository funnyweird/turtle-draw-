from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
IMAGEM_PATH = RAW_DIR / "dog.jpg"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# carregar imagem (OpenCV biblioteca de visão computacional com funções prontas - só posso usar pra carregar imagem aqui)

imagem = cv2.imread(str(IMAGEM_PATH))
if imagem is None:
    raise FileNotFoundError(f"Imagem não encontrada: {IMAGEM_PATH}")

# inverter pra RGB pq OpenCV carrega em BGR

imagem_rgb = imagem[:, :, ::-1]

#converser pra escala de cinza - formula padrão
R = imagem_rgb[:, :, 0].astype(np.float64)
G = imagem_rgb[:, :, 1].astype(np.float64)
B = imagem_rgb[:, :, 2].astype(np.float64)

cinza = 0.299 * R + 0.587 * G + 0.114 * B

# blur

def criar_kernel_gaussiano(tamanho, sigma):
#criar grade de coordenadas centralizadas no zero
    centro = tamanho // 2
    kernel = np.zeros((tamanho, tamanho))
    
    for i in range(tamanho):
        for j in range(tamanho):
            x = i - centro
            y = j - centro

# fórmula gaussiana pra quanto mais longe do centro, menor o peso
            kernel[i, j] = np.exp(-(x**2 + y**2) / (2 * sigma**2))
    
# normaliza pra soma total ser 1 (não alterar o brilho geral)
    kernel = kernel / kernel.sum()
    return kernel

def aplicar_convolucao(imagem, kernel):
    altura, largura = imagem.shape
    k = kernel.shape[0] // 2  # margem das bordas
    resultado = np.zeros_like(imagem)
    
# percorre cada pixel da imagem e evita as bordas
    for i in range(k, altura - k):
        for j in range(k, largura - k):
# recorta a vizinhança do pixel atual
            regiao = imagem[i-k:i+k+1, j-k:j+k+1]
# multiplica pelo kernel e soma tudo
            resultado[i, j] = np.sum(regiao * kernel)
    
    return resultado

kernel = criar_kernel_gaussiano(tamanho=5, sigma=1.0)
print("Aplicando blur... (pode demorar alguns segundos)")
imagem_blur = aplicar_convolucao(cinza, kernel)
print("Blur concluído!")

#detecção de borda com Sobol (percebe mudanças bruscas de brilho)
def sobel(imagem):
    # kernels para variação horizontal e vertical
    kernel_x = np.array([[-1, 0, 1],
                         [-2, 0, 2],
                         [-1, 0, 1]], dtype=np.float64)
    kernel_y = np.array([[-1, -2, -1],
                         [ 0,  0,  0],
                         [ 1,  2,  1]], dtype=np.float64)

    # aplica os kernels na imagem com blur
    gx = aplicar_convolucao(imagem, kernel_x)
    gy = aplicar_convolucao(imagem, kernel_y)

    # combina os dois - quanto maior mais forte a borda
    magnitude = np.sqrt(gx**2 + gy**2)

    # normaliza escala 0-255
    magnitude = (magnitude / magnitude.max()) * 255
    
    return magnitude
print("Aplicando Sobel...")
bordas = sobel(imagem_blur)
print("Bordas detectadas!")

# binarização
def binarizar(imagem, limiar):
#pixels acima do limiar viram 255 (borda), abaixo viram 0 (fundo)
    resultado = np.where(imagem > limiar, 255, 0).astype(np.uint8)
    return resultado

bordas_binarias = binarizar(bordas, limiar=30)

#planejamento do caminho
def extrair_pontos(bordas_binarias, max_pontos=500):
    # np.argwhere retorna as coordenadas de todos os pixels brancos
    pontos = np.argwhere(bordas_binarias == 255)
    
    # Amostragem: pega 1 a cada N pontos pra não sobrecarregar a tartaruga
    passo = max(1, len(pontos) // max_pontos)
    pontos_reduzidos = pontos[::passo]
    
    return pontos_reduzidos

def mapear_para_turtlesim(pontos, largura_img, altura_img, turtle_max=10.0):
    pontos_turtle = []
    for (linha, coluna) in pontos:
        # Converte pixel pra coordenada do turtlesim (0 a 10)
        x = (coluna / largura_img) * turtle_max
        # Inverte o eixo y porque na imagem y cresce pra baixo,
        # no turtlesim y cresce pra cima
        y = ((altura_img - linha) / altura_img) * turtle_max
        pontos_turtle.append((x, y))
    return pontos_turtle

def ordenar_por_vizinho_mais_proximo(pontos):
    if len(pontos) == 0:
        return pontos
    
    pontos = list(pontos)
    ordenados = [pontos.pop(0)]
    
    while pontos:
        atual = ordenados[-1]
        # Calcula distância do ponto atual pra todos os restantes
        distancias = [np.sqrt((p[0]-atual[0])**2 + (p[1]-atual[1])**2) for p in pontos]
        # Pega o índice do mais próximo
        idx = int(np.argmin(distancias))
        ordenados.append(pontos.pop(idx))
    
    return ordenados

altura_img, largura_img = bordas_binarias.shape
pontos = extrair_pontos(bordas_binarias, max_pontos=500)
pontos_turtle = mapear_para_turtlesim(pontos, largura_img, altura_img)
print("Ordenando pontos...")
pontos_turtle = ordenar_por_vizinho_mais_proximo(pontos_turtle)
print("Ordenação concluída!")

print(f"Total de pontos extraídos: {len(pontos_turtle)}")
print(f"Primeiro ponto: {pontos_turtle[0]}")
print(f"Último ponto: {pontos_turtle[-1]}")

# coloca as imagens lado a lado
plt.figure(figsize=(20, 5))

plt.subplot(1, 5, 1)
plt.title('Original')
plt.imshow(imagem_rgb)

plt.subplot(1, 5, 2)
plt.title('Cinza')
plt.imshow(cinza, cmap='gray')

plt.subplot(1, 5, 3)
plt.title('Blur')
plt.imshow(imagem_blur, cmap='gray')

plt.subplot(1, 5, 4)
plt.title('Bordas (Sobel)')
plt.imshow(bordas, cmap='gray')

plt.subplot(1, 5, 5)
plt.title('Binarizada')
plt.imshow(bordas_binarias, cmap='gray')

resultado_png = PROCESSED_DIR / "resultado_cinza.png"
pontos_npy = PROCESSED_DIR / "pontos_turtle.npy"

plt.savefig(resultado_png)
print(f"Imagem salva em {resultado_png}")

np.save(pontos_npy, pontos_turtle)
print(f"Pontos salvos em {pontos_npy}! Total: {len(pontos_turtle)}")
