import os

import MySQLdb

from app import load_env_file


def split_sql(script):
    statements = []
    current = []
    in_single_quote = False

    for char in script:
        if char == "'":
            in_single_quote = not in_single_quote
        if char == ";" and not in_single_quote:
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(char)

    trailing = "".join(current).strip()
    if trailing:
        statements.append(trailing)
    return statements


def main():
    load_env_file()
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")

    if not password:
        raise SystemExit(
            "MYSQL_PASSWORD est vide dans .env. Renseignez le mot de passe MySQL, puis relancez: python init_db.py"
        )

    connection = MySQLdb.connect(host=host, port=port, user=user, passwd=password)
    cursor = connection.cursor()

    with open("schema.sql", encoding="utf-8") as schema_file:
        for statement in split_sql(schema_file.read()):
            cursor.execute(statement)

    connection.commit()
    cursor.close()
    connection.close()
    print("Base ecommerce_app initialisee avec succes.")


if __name__ == "__main__":
    main()
