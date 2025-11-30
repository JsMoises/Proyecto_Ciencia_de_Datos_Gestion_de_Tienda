from config.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    try:
        conn.execute(text("ALTER TABLE clientes ADD COLUMN is_casual BOOLEAN DEFAULT 0"))
        print('Columna is_casual añadida')
    except Exception as e:
        print('No se añadió la columna (ya existe o error):', e)
