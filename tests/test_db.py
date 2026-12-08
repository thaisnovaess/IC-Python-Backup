"""Testes do banco. Usam sempre um banco temporário (tmp_path),
nunca o dados_libras.sqlite do dataset."""

import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

from database.db import (
    conectar,
    conectar_somente_leitura,
    criar_tabelas,
    salvar_gravacao,
)

RAIZ = Path(__file__).resolve().parent.parent


def linhas_falsas(num_frames, num_maos=1):
    """Gera linhas (frame_num, hand_id, landmark_id, x, y, z) sintéticas."""
    return [
        (frame, mao, ponto, 0.5, 0.5, 0.0)
        for frame in range(1, num_frames + 1)
        for mao in range(num_maos)
        for ponto in range(21)
    ]


@pytest.fixture
def banco(tmp_path):
    caminho = tmp_path / "teste.sqlite"
    criar_tabelas(caminho)
    return caminho


def contar(banco, tabela):
    with closing(sqlite3.connect(banco)) as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]


def test_salvar_gravacao_insere_todas_as_linhas(banco):
    sinal_id = salvar_gravacao("oi", linhas_falsas(30, num_maos=2), "teste", db_path=banco)

    assert sinal_id == 1
    assert contar(banco, "sinais") == 1
    assert contar(banco, "hand_landmarks") == 30 * 2 * 21


def test_gravacao_vazia_nao_cria_sinal(banco):
    assert salvar_gravacao("oi", [], db_path=banco) is None
    assert contar(banco, "sinais") == 0


def test_erro_no_meio_desfaz_tudo(banco):
    linhas = linhas_falsas(5)
    linhas.append((6, 0, 0, None, 0.5, 0.0))  # x NULL viola NOT NULL

    with pytest.raises(sqlite3.IntegrityError):
        salvar_gravacao("oi", linhas, db_path=banco)

    # Rollback: nem o sinal nem os landmarks anteriores ficaram no banco
    assert contar(banco, "sinais") == 0
    assert contar(banco, "hand_landmarks") == 0


def test_chave_estrangeira_e_verificada(banco):
    with closing(conectar(banco)) as conn, pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO hand_landmarks (sinal_id, frame_num, hand_id, landmark_id, x, y, z) "
            "VALUES (999, 0, 0, 0, 0, 0, 0)"
        )


def test_somente_leitura_nao_cria_banco(tmp_path):
    inexistente = tmp_path / "nao_existe.sqlite"
    with pytest.raises(FileNotFoundError):
        conectar_somente_leitura(inexistente)
    assert not inexistente.exists()


def test_somente_leitura_nao_escreve(banco):
    with closing(conectar_somente_leitura(banco)) as conn, pytest.raises(sqlite3.OperationalError):
        conn.execute("INSERT INTO sinais (nome_sinal) VALUES ('x')")


def test_ver_dados_funciona_de_outra_pasta(banco, tmp_path):
    salvar_gravacao("oi", linhas_falsas(1), db_path=banco)
    outra_pasta = tmp_path / "outra"
    outra_pasta.mkdir()

    resultado = subprocess.run(
        [sys.executable, str(RAIZ / "ver_dados.py"), "--db", str(banco)],
        cwd=outra_pasta,
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 0, resultado.stderr
    assert "'oi'" in resultado.stdout
    # Não criou nenhum banco novo na pasta de onde foi executado
    assert list(outra_pasta.iterdir()) == []
