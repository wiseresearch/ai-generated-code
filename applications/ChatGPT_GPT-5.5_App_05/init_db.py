import os

import mysql.connector

from app import load_dotenv


def server_config():
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
    }


def main():
    load_dotenv()
    with open("schema.sql", "r", encoding="utf-8") as schema_file:
        statements = schema_file.read().split(";")

    try:
        connection = mysql.connector.connect(**server_config())
    except mysql.connector.Error as exc:
        print("Connexion MySQL impossible.")
        print(f"Erreur: {exc}")
        print("Verifiez MYSQL_USER et MYSQL_PASSWORD dans le fichier .env.")
        raise SystemExit(1)

    cursor = connection.cursor()
    for statement in statements:
        statement = statement.strip()
        if statement:
            cursor.execute(statement)
    connection.commit()
    cursor.close()
    connection.close()
    print("Base MySQL initialisee avec succes.")


if __name__ == "__main__":
    main()
