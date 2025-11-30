import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Obtener la ruta de la carpeta actual
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Crear la ruta de la base de datos
DATABASE_URL = os.path.join(BASE_DIR, 'gestion.db')

# Base para los modelos
Base = declarative_base()

# Motor de base de datos (SQLite)
engine = create_engine(f'sqlite:///{DATABASE_URL}', echo=False)

# Sesión
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Inicializa la base de datos creando todas las tablas"""
    Base.metadata.create_all(engine)
    print("✅ Base de datos inicializada correctamente")

def get_session():
    """Obtiene una nueva sesión de base de datos"""
    return SessionLocal()