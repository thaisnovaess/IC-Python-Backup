"""Acesso ao banco SQLite da coleta.

O esquema das tabelas é o mesmo da versão anterior: os dados já coletados
continuam compatíveis. A mudança de esquema (participantes, sessões,
lateralidade) fica para a Etapa 2.

O que mudou em relação à versão anterior:
- Cada gravação é salva numa única transação (um commit), em vez de um
  commit por ponto. Se algo falhar no meio, nada fica pela metade.
- As chaves estrangeiras passam a ser verificadas (PRAGMA foreign_keys).
- O caminho do banco pode ser passado como argumento (testes usam um banco
  temporário, nunca o banco do dataset).
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import config

ESQUEMA = """
CREATE TABLE IF NOT EXISTS sinais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_sinal TEXT NOT NULL,
    observacao TEXT
);

CREATE TABLE IF NOT EXISTS hand_landmarks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sinal_id INTEGER NOT NULL,
    frame_num INTEGER NOT NULL,
    hand_id INTEGER NOT NULL,
    landmark_id INTEGER NOT NULL,
    x REAL NOT NULL,
    y REAL NOT NULL,
    z REAL NOT NULL,
    FOREIGN KEY (sinal_id) REFERENCES sinais(id)
);
"""


def _caminho(db_path):
    return Path(db_path) if db_path is not None else config.DB_PATH


def conectar(db_path=None):
    """Abre uma conexão de escrita com as chaves estrangeiras ativadas."""
    conn = sqlite3.connect(_caminho(db_path))
    # O SQLite ignora FOREIGN KEY se isto não for ativado em cada conexão
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def conectar_somente_leitura(db_path=None):
    """Abre o banco só para leitura. Falha se o arquivo não existir,
    em vez de criar um banco vazio sem querer."""
    caminho = _caminho(db_path).resolve()
    if not caminho.exists():
        raise FileNotFoundError(f"Banco não encontrado: {caminho}")
    return sqlite3.connect(f"{caminho.as_uri()}?mode=ro", uri=True)


def criar_tabelas(db_path=None):
    """Cria as tabelas, se ainda não existirem."""
    with closing(conectar(db_path)) as conn:
        conn.executescript(ESQUEMA)
        conn.commit()


def salvar_gravacao(nome_sinal, linhas_landmarks, observacao=None, db_path=None):
    """Salva uma gravação inteira numa única transação.

    linhas_landmarks: lista de tuplas
        (frame_num, hand_id, landmark_id, x, y, z)

    Retorna o id do sinal criado, ou None se não havia landmarks
    (assim não sobram sinais vazios no banco).
    """
    if not linhas_landmarks:
        return None

    with closing(conectar(db_path)) as conn:
        # "with conn" abre uma transação: commit no final, rollback se der erro
        with conn:
            cursor = conn.execute(
                "INSERT INTO sinais (nome_sinal, observacao) VALUES (?, ?)",
                (nome_sinal, observacao),
            )
            sinal_id = cursor.lastrowid
            conn.executemany(
                """
                INSERT INTO hand_landmarks
                    (sinal_id, frame_num, hand_id, landmark_id, x, y, z)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [(sinal_id, *linha) for linha in linhas_landmarks],
            )
    return sinal_id
