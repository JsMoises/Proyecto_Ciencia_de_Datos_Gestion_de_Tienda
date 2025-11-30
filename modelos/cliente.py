from sqlalchemy import Column, Integer, String, Boolean
from config.database import Base 

class Cliente(Base):
    __tablename__ = 'clientes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=True)
    telefono = Column(String(20))
    is_casual = Column(Boolean, default=False)
    compras_totales = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Cliente(id={self.id}, nombre='{self.nombre}')>"