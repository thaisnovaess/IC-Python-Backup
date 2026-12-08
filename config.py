"""Configurações centrais do projeto.

Todos os caminhos e parâmetros ficam aqui, para que nenhum script dependa
da pasta de onde é executado (problema antigo do ver_dados.py).
"""

import os
from pathlib import Path

# Pasta raiz do repositório (onde está este arquivo)
RAIZ = Path(__file__).resolve().parent

# Banco de dados da coleta.
# Pode ser trocado pela variável de ambiente LIBRAS_DB_PATH
# (útil para testes ou para usar uma cópia do banco).
DB_PATH = Path(os.environ.get("LIBRAS_DB_PATH", RAIZ / "dados_libras.sqlite"))

# Modelo do MediaPipe Hand Landmarker (Tasks API).
# O arquivo não vem no pacote mediapipe: baixe com scripts/baixar_modelo.py
MODELO_MAOS_PATH = RAIZ / "modelos" / "mediapipe" / "hand_landmarker.task"
MODELO_MAOS_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)
# Hash SHA-256 do arquivo baixado em 2026-12-08. Se mudar, o modelo mudou.
MODELO_MAOS_SHA256 = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"

# Parâmetros do detector (os mesmos valores usados na versão antiga com mp.solutions)
NUM_MAOS = 2
CONFIANCA_DETECCAO = 0.5
CONFIANCA_PRESENCA = 0.5
CONFIANCA_RASTREAMENTO = 0.5

# Índice da câmera para o OpenCV
INDICE_CAMERA = 0
