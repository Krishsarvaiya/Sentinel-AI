import sqlite3

conn = sqlite3.connect("clipboard_logs.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS logs (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    content TEXT,

    risk_score INTEGER
)
""")

conn.commit()


def save_log(content, score):

    cursor.execute("""

    INSERT INTO logs(content, risk_score)

    VALUES(?, ?)

    """, (content, score))

    conn.commit()
