import os

import mysql.connector

from app import db_config, load_dotenv


def main():
    load_dotenv()
    cfg = db_config()
    masked = cfg.copy()
    masked["password"] = "***" if masked.get("password") else ""
    print("Configuration chargee:")
    print(masked)

    try:
        connection = mysql.connector.connect(**cfg)
    except mysql.connector.Error as exc:
        print("Connexion MySQL: ECHEC")
        print(exc)
        print("Cause probable: identifiants MySQL incorrects ou base non initialisee.")
        return 1

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE()")
    print("Connexion MySQL: OK")
    print("Base active:", cursor.fetchone()[0])

    ok = True
    for table in ["users", "products", "promotions", "orders", "order_items", "comments"]:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            print(f"{table}: {cursor.fetchone()[0]} ligne(s)")
        except mysql.connector.Error as exc:
            print(f"{table}: manquante ou inaccessible ({exc})")
            ok = False

    cursor.close()
    connection.close()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
