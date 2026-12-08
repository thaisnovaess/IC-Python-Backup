"""Baixa o modelo do MediaPipe Hand Landmarker e confere o hash SHA-256.

Uso (na raiz do repositório):
    python scripts/baixar_modelo.py
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

# Permite importar config.py, que está na pasta acima
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402


def sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def main():
    destino = config.MODELO_MAOS_PATH
    destino.parent.mkdir(parents=True, exist_ok=True)

    if destino.exists() and sha256_arquivo(destino) == config.MODELO_MAOS_SHA256:
        print("Modelo já está baixado e íntegro:", destino)
        return

    print("Baixando", config.MODELO_MAOS_URL)
    temporario = destino.with_suffix(".parcial")
    urllib.request.urlretrieve(config.MODELO_MAOS_URL, temporario)

    hash_baixado = sha256_arquivo(temporario)
    if hash_baixado != config.MODELO_MAOS_SHA256:
        temporario.unlink()
        sys.exit(
            "O hash do arquivo baixado não confere.\n"
            f"  esperado: {config.MODELO_MAOS_SHA256}\n"
            f"  obtido:   {hash_baixado}\n"
            "O modelo publicado pode ter mudado. Não use sem investigar."
        )

    temporario.replace(destino)
    print("Modelo salvo em", destino)


if __name__ == "__main__":
    main()
