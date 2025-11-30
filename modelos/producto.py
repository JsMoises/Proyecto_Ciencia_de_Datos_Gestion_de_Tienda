from sqlalchemy import Column, Integer, String, Float
from config.database import Base 

class Producto(Base):
    __tablename__ = 'productos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    precio = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    categoria = Column(String(50))
    
    def __repr__(self):
        return f"<Producto(id={self.id}, nombre='{self.nombre}', stock={self.stock})>"