# Reconhecimento de LIBRAS com visão computacional

Projeto de iniciação científica: reconhecimento de sinais da Língua Brasileira de Sinais (LIBRAS) a partir dos landmarks das mãos extraídos com o MediaPipe.

**Estado atual:** coleta de dados. O programa abre a webcam, detecta até duas mãos e grava as coordenadas dos 21 pontos de cada mão num banco SQLite. Pré-processamento, modelo e reconhecimento ainda não existem.

## Instalação

Requer Python 3.12 ou 3.13 (testado com 3.13).

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements-dev.txt
python scripts/baixar_modelo.py
```

O último comando baixa o modelo do MediaPipe (cerca de 7,8 MB) para `modelos/mediapipe/` e confere o hash SHA-256.

## Uso

```bash
python main.py       # coleta: G grava, S salva, ESC sai
python ver_dados.py  # mostra um resumo do banco (somente leitura)
pytest               # roda os testes
```

O banco fica em `dados_libras.sqlite`, na raiz do repositório. Para usar outro arquivo, defina a variável de ambiente `LIBRAS_DB_PATH`.

## Estrutura

| Caminho | Responsabilidade |
| --- | --- |
| `main.py` | Coleta pela webcam |
| `ver_dados.py` | Leitura do banco |
| `config.py` | Caminhos e parâmetros |
| `camera/hand_tracking.py` | Detector de mãos (MediaPipe Tasks API) e desenho |
| `database/db.py` | Esquema e gravação no SQLite |
| `scripts/baixar_modelo.py` | Download do modelo do MediaPipe |
| `tests/` | Testes automatizados |
| `docs/decisoes.md` | Registro das decisões técnicas e metodológicas |

## Dados

Os dados coletados **não** vão para o GitHub (`*.sqlite` e `dados/` estão no `.gitignore`). Faça backup do banco fora do repositório.

Para o teste do detector com uma imagem real, coloque uma foto da sua mão em `tests/fixtures/mao.jpg`. Essa pasta também fica fora do Git.
