import mysql.connector
import os
from dotenv import load_dotenv

# Load .env values
load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "ai_risk")

def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        use_pure=True  # avoids named-pipe fallback on Windows
    )


def insert_report(input_text, llm_output, evaluation_json):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO requests (input_text, llm_output, evaluation_json)
        VALUES (%s, %s, %s)
    """

    cursor.execute(query, (input_text, llm_output, evaluation_json))
    conn.commit()

    report_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return report_id


def fetch_all_reports():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM requests ORDER BY created_at DESC")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows

print("Loaded MySQL ENV:", MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD)
