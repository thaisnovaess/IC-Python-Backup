"""Coleta de landmarks das mãos para o dataset de LIBRAS.

Teclas:
    G   começa a gravar
    S   para e salva a gravação no banco
    ESC sai (se estiver gravando, salva antes de sair)
"""

import cv2

from camera.hand_tracking import DetectorMaos, desenhar_maos, iniciar_camera
from database.db import criar_tabelas, salvar_gravacao


def salvar(nome_sinal, linhas):
    sinal_id = salvar_gravacao(nome_sinal, linhas, observacao="coleta manual")
    if sinal_id is None:
        print("Nenhuma mão detectada durante a gravação: nada foi salvo.")
    else:
        print(f"Gravação salva: {nome_sinal} | ID: {sinal_id} | {len(linhas)} pontos")


def main():
    criar_tabelas()

    nome_sinal = input("Digite o nome do sinal que vai gravar: ").strip()

    print("Pressione G para começar a gravar")
    print("Pressione S para parar e salvar")
    print("Pressione ESC para sair")

    camera = iniciar_camera()
    gravando = False
    numero_frame = 0
    # Linhas da gravação atual: (frame_num, hand_id, landmark_id, x, y, z).
    # Ficam em memória e vão para o banco de uma vez, ao parar.
    linhas = []

    try:
        with DetectorMaos() as detector:
            while True:
                deu_certo, frame = camera.read()
                if not deu_certo:
                    print("Não foi possível acessar a câmera")
                    break

                maos, _timestamp_ms = detector.detectar(frame)
                desenhar_maos(frame, maos)

                if gravando:
                    # hand_id continua sendo a ordem em que o MediaPipe devolveu
                    # as mãos, como na versão anterior (esquema compatível).
                    # A lateralidade (esquerda/direita) entra no banco na Etapa 2.
                    for id_mao, mao in enumerate(maos):
                        for id_ponto, (x, y, z) in enumerate(mao.landmarks):
                            linhas.append((numero_frame, id_mao, id_ponto, x, y, z))

                status = "GRAVANDO" if gravando else "PARADO"
                cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.imshow("LIBRAS - Coleta", frame)

                tecla = cv2.waitKey(1) & 0xFF

                if tecla == 27:  # ESC
                    if gravando:
                        salvar(nome_sinal, linhas)
                    break

                elif tecla == ord("g"):
                    if gravando:
                        print("Já está gravando. Pressione S para salvar antes.")
                    else:
                        gravando = True
                        numero_frame = 0
                        linhas = []
                        print(f"Gravando o sinal: {nome_sinal}")

                elif tecla == ord("s") and gravando:
                    gravando = False
                    salvar(nome_sinal, linhas)
                    linhas = []

                if gravando:
                    numero_frame += 1
    finally:
        # Sempre libera a câmera, mesmo se der erro ou Ctrl+C
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
