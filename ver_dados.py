"""Mostra um resumo do banco da coleta (somente leitura).

Uso:
    python ver_dados.py
    python ver_dados.py --db caminho/para/outro.sqlite
"""

import argparse
from contextlib import closing

import config
from database.db import conectar_somente_leitura


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=config.DB_PATH, help="caminho do banco")
    args = parser.parse_args()

    with closing(conectar_somente_leitura(args.db)) as conn:
        print("Banco:", args.db)

        print("\nTabela sinais:")
        for linha in conn.execute("SELECT * FROM sinais"):
            print(linha)

        print("\nAlguns landmarks:")
        for linha in conn.execute("SELECT * FROM hand_landmarks LIMIT 10"):
            print(linha)


if __name__ == "__main__":
    main()
