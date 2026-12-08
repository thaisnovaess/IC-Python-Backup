"""Testes do detector de mãos.

Precisam do modelo baixado (python scripts/baixar_modelo.py);
sem ele, são pulados.
"""

from pathlib import Path

import cv2
import numpy as np
import pytest

import config

pytestmark = pytest.mark.skipif(
    not config.MODELO_MAOS_PATH.exists(),
    reason="modelo do MediaPipe não baixado (rode scripts/baixar_modelo.py)",
)

FOTO_MAO = Path(__file__).resolve().parent / "fixtures" / "mao.jpg"


def test_imagem_preta_nao_tem_maos():
    from camera.hand_tracking import DetectorMaos

    with DetectorMaos() as detector:
        maos, _ = detector.detectar(np.zeros((480, 640, 3), dtype=np.uint8))
    assert maos == []


def test_timestamps_sao_estritamente_crescentes():
    from camera.hand_tracking import DetectorMaos

    preto = np.zeros((120, 160, 3), dtype=np.uint8)
    with DetectorMaos() as detector:
        tempos = [detector.detectar(preto)[1] for _ in range(5)]
    assert all(b > a for a, b in zip(tempos, tempos[1:]))


@pytest.mark.skipif(not FOTO_MAO.exists(), reason="coloque uma foto da sua mão em tests/fixtures/mao.jpg")
def test_foto_com_mao_tem_21_pontos():
    from camera.hand_tracking import DetectorMaos

    frame = cv2.imread(str(FOTO_MAO))
    with DetectorMaos() as detector:
        maos, _ = detector.detectar(frame)

    assert len(maos) >= 1
    for mao in maos:
        assert len(mao.landmarks) == 21
        assert len(mao.landmarks_mundo) == 21
        assert mao.lateralidade in ("Left", "Right")
