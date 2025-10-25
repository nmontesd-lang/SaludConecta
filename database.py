import pyodbc
def get_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=Nancy_Montes;"
        "DATABASE=Analisis2;"
        "UID=sa;"
        "PWD=SQL123;"
    )
    return conn
