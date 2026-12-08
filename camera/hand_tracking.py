"""Detecção de mãos com o MediaPipe Hand Landmarker (Tasks API).

Este módulo esconde os detalhes do MediaPipe do resto do projeto:
quem usa só chama DetectorMaos.detectar(frame_bgr) e recebe uma lista
de MaoDetectada. Se a versão do MediaPipe mudar de novo, só este arquivo
precisa ser alterado.
"""

import time
from dataclasses import dataclass

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

import config

# Pares de pontos ligados no desenho da mão (pulso-polegar, pulso-indicador, ...)
CONEXOES_MAO = [(c.start, c.end) for c in vision.HandLandmarksConnections.HAND_CONNECTIONS]


@dataclass
class MaoDetectada:
    """Uma mão encontrada em um frame."""

    # "Left" ou "Right", como o MediaPipe informa. Atenção: o MediaPipe assume
    # imagem espelhada (selfie); com a imagem crua da webcam, os lados saem trocados.
    lateralidade: str
    # Confiança da lateralidade (0 a 1)
    confianca_lateralidade: float
    # 21 tuplas (x, y, z): x e y normalizados pela largura/altura da imagem (0 a 1),
    # z é a profundidade relativa ao pulso
    landmarks: list
    # 21 tuplas (x, y, z) em metros, com origem aproximada no centro da mão
    landmarks_mundo: list


def iniciar_camera(indice=config.INDICE_CAMERA):
    """Abre a webcam com o OpenCV."""
    return cv2.VideoCapture(indice)


class DetectorMaos:
    """Envolve o HandLandmarker do MediaPipe em modo VIDEO."""

    def __init__(
        self,
        caminho_modelo=config.MODELO_MAOS_PATH,
        num_maos=config.NUM_MAOS,
        confianca_deteccao=config.CONFIANCA_DETECCAO,
        confianca_presenca=config.CONFIANCA_PRESENCA,
        confianca_rastreamento=config.CONFIANCA_RASTREAMENTO,
    ):
        if not caminho_modelo.exists():
            raise FileNotFoundError(
                f"Modelo do MediaPipe não encontrado em {caminho_modelo}. "
                "Rode: python scripts/baixar_modelo.py"
            )

        opcoes = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(caminho_modelo)),
            # VIDEO: usa o frame anterior para rastrear a mão (equivale ao
            # static_image_mode=False da API antiga). Exige timestamps crescentes.
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_maos,  # o padrão da Tasks API é 1
            min_hand_detection_confidence=confianca_deteccao,
            min_hand_presence_confidence=confianca_presenca,
            min_tracking_confidence=confianca_rastreamento,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(opcoes)
        self._inicio = time.monotonic()
        self._ultimo_timestamp_ms = -1

    def _proximo_timestamp_ms(self):
        """Milissegundos desde o início, sempre estritamente crescentes."""
        agora = int((time.monotonic() - self._inicio) * 1000)
        # Dois frames no mesmo milissegundo fariam o MediaPipe recusar o segundo
        agora = max(agora, self._ultimo_timestamp_ms + 1)
        self._ultimo_timestamp_ms = agora
        return agora

    def detectar(self, frame_bgr, timestamp_ms=None):
        """Detecta mãos em um frame BGR do OpenCV.

        Retorna (lista de MaoDetectada, timestamp_ms usado).
        """
        if timestamp_ms is None:
            timestamp_ms = self._proximo_timestamp_ms()
        else:
            self._ultimo_timestamp_ms = timestamp_ms

        # O OpenCV usa BGR, mas o MediaPipe espera RGB
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        imagem = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        resultado = self._landmarker.detect_for_video(imagem, timestamp_ms)

        maos = []
        for pontos, lado, pontos_mundo in zip(
            resultado.hand_landmarks,
            resultado.handedness,
            resultado.hand_world_landmarks,
        ):
            maos.append(
                MaoDetectada(
                    lateralidade=lado[0].category_name,
                    confianca_lateralidade=lado[0].score,
                    landmarks=[(p.x, p.y, p.z) for p in pontos],
                    landmarks_mundo=[(p.x, p.y, p.z) for p in pontos_mundo],
                )
            )
        return maos, timestamp_ms

    def fechar(self):
        self._landmarker.close()

    # Permite usar "with DetectorMaos() as detector:"
    def __enter__(self):
        return self

    def __exit__(self, *erro):
        self.fechar()


def desenhar_maos(frame_bgr, maos):
    """Desenha os pontos e as ligações de cada mão no frame (in-place)."""
    altura, largura = frame_bgr.shape[:2]
    for mao in maos:
        pixels = [(int(x * largura), int(y * altura)) for x, y, _ in mao.landmarks]
        for inicio, fim in CONEXOES_MAO:
            cv2.line(frame_bgr, pixels[inicio], pixels[fim], (255, 255, 255), 2)
        for ponto in pixels:
            cv2.circle(frame_bgr, ponto, 4, (0, 0, 255), -1)
