import logging
from typing import Optional, Tuple

from config.database import get_session
from modelos.producto import Producto

logger = logging.getLogger(__name__)


class ProductoManager:

    @staticmethod
    def crear(nombre: str, precio: float, stock: int, categoria: str = "General") -> Tuple[bool, str]:
        """Crea un nuevo producto con validaciones básicas."""
        if not nombre or not nombre.strip():
            return False, "Nombre inválido"
        try:
            precio = float(precio)
        except Exception:
            return False, "Precio inválido"
        try:
            stock = int(stock)
        except Exception:
            return False, "Stock inválido"
        if precio < 0 or stock < 0:
            return False, "Precio o stock no pueden ser negativos"

        session = get_session()
        try:
            producto = Producto(nombre=nombre.strip(), precio=precio, stock=stock, categoria=categoria)
            session.add(producto)
            session.commit()
            logger.info("Producto creado: %s", producto.id)
            return True, "Producto creado exitosamente"
        except Exception as e:
            session.rollback()
            logger.exception("Error creando producto")
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def listar():
        """Lista todos los productos."""
        session = get_session()
        try:
            productos = session.query(Producto).all()
            # Forzar la carga de datos antes de cerrar
            for producto in productos:
                _ = producto.nombre
                _ = producto.precio
            return productos
        except Exception:
            logger.exception("Error listando productos")
            return []
        finally:
            session.close()
    
    @staticmethod
    def buscar(producto_id):
        """Busca un producto por ID."""
        session = get_session()
        try:
            return session.query(Producto).filter_by(id=producto_id).first()
        except Exception:
            logger.exception("Error buscando producto %s", producto_id)
            return None
        finally:
            session.close()
    
    @staticmethod
    def actualizar(producto_id, **kwargs) -> Tuple[bool, str]:
        """Actualiza un producto. Retorna (ok, mensaje)."""
        session = get_session()
        try:
            producto = session.query(Producto).filter_by(id=producto_id).first()
            if not producto:
                return False, "Producto no encontrado"

            # Validaciones específicas
            if 'precio' in kwargs:
                try:
                    precio_val = float(kwargs['precio'])
                except Exception:
                    return False, "Precio inválido"
                if precio_val < 0:
                    return False, "Precio no puede ser negativo"
                kwargs['precio'] = precio_val

            if 'stock' in kwargs:
                try:
                    stock_val = int(kwargs['stock'])
                except Exception:
                    return False, "Stock inválido"
                if stock_val < 0:
                    return False, "Stock no puede ser negativo"
                kwargs['stock'] = stock_val

            for key, value in kwargs.items():
                if hasattr(producto, key):
                    # limpieza básica para nombres/categoría
                    if key in ('nombre', 'categoria') and isinstance(value, str):
                        value = value.strip()
                    setattr(producto, key, value)

            session.commit()
            logger.info("Producto actualizado: %s", producto_id)
            return True, "Producto actualizado"
        except Exception as e:
            session.rollback()
            logger.exception("Error actualizando producto %s", producto_id)
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def eliminar(producto_id) -> Tuple[bool, str]:
        """Elimina un producto."""
        session = get_session()
        try:
            producto = session.query(Producto).filter_by(id=producto_id).first()
            if not producto:
                return False, "Producto no encontrado"

            session.delete(producto)
            session.commit()
            logger.info("Producto eliminado: %s", producto_id)
            return True, "Producto eliminado"
        except Exception as e:
            session.rollback()
            logger.exception("Error eliminando producto %s", producto_id)
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def reducir_stock(producto_id, cantidad) -> Tuple[bool, str]:
        """Reduce el stock de un producto."""
        try:
            cantidad = int(cantidad)
        except Exception:
            return False, "Cantidad inválida"
        if cantidad <= 0:
            return False, "La cantidad debe ser mayor a cero"

        session = get_session()
        try:
            producto = session.query(Producto).filter_by(id=producto_id).first()
            if not producto:
                return False, "Producto no encontrado"

            if producto.stock < cantidad:
                return False, "Stock insuficiente"

            producto.stock -= cantidad
            session.commit()
            logger.info("Stock reducido %s unidades del producto %s", cantidad, producto_id)
            return True, "Stock actualizado"
        except Exception as e:
            session.rollback()
            logger.exception("Error reduciendo stock para %s", producto_id)
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def productos_bajo_stock(limite: int = 10):
        """Retorna productos con stock bajo."""
        session = get_session()
        try:
            productos = session.query(Producto).filter(Producto.stock <= limite).all()
            for p in productos:
                _ = p.nombre
            return productos
        except Exception:
            logger.exception("Error obteniendo productos bajo stock")
            return []
        finally:
            session.close()