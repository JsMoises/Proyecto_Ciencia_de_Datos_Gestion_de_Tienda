from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base

class Venta(Base):
    __tablename__ = 'ventas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cliente_id = Column(Integer, ForeignKey('clientes.id'), nullable=True)
    producto_id = Column(Integer, ForeignKey('productos.id'))
    cantidad = Column(Integer, nullable=False)
    total = Column(Float, nullable=False)
    fecha = Column(DateTime, default=datetime.now)
    descuento = Column(Float, default=0.0)
    
    # Relaciones
    cliente = relationship("Cliente", backref="ventas")
    producto = relationship("Producto", backref="ventas")
    
    def __repr__(self):
        return f"<Venta(id={self.id}, total={self.total})>"