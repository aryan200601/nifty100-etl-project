import sqlite3

def create_database():
    conn = sqlite3.connect("db/nifty100.db")

    with open("db/schema.sql","r") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()

    print("Database created")

if __name__ == "__main__":
    create_database()
