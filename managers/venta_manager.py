import logging
from typing import Tuple, Optional

from config.database import get_session
from modelos.venta import Venta
from modelos.cliente import Cliente
from modelos.producto import Producto
from managers.cliente_manager import ClienteManager
from managers.producto_manager import ProductoManager
from sqlalchemy.orm import joinedload

logger = logging.getLogger(__name__)


class VentaManager:

    @staticmethod
    def realizar_venta(cliente_id, producto_id, cantidad) -> Tuple[bool, str]:
        """Realiza una venta en una sola transacción.

        Usa la misma sesión para garantizar consistencia al crear la venta,
        reducir stock e incrementar contador de cliente.
        """
        try:
            cantidad = int(cantidad)
        except Exception:
            return False, "Cantidad inválida"
        if cantidad <= 0:
            return False, "La cantidad debe ser mayor a cero"

        session = get_session()
        try:
            # Cargar producto
            producto = session.query(Producto).filter_by(id=producto_id).first()
            if not producto:
                return False, "Producto no encontrado"

            if producto.stock < cantidad:
                return False, f"Stock insuficiente. Disponible: {producto.stock}"

            descuento = 0.0
            es_cliente_frecuente = False

            cliente = None
            if cliente_id is not None:
                cliente = session.query(Cliente).filter_by(id=cliente_id).first()
                if not cliente:
                    return False, "Cliente no encontrado"
                # No aplicar descuento ni contar compras para clientes casuales
                if not getattr(cliente, 'is_casual', False):
                    es_cliente_frecuente = (cliente.compras_totales or 0) >= 3

            total = producto.precio * cantidad
            if es_cliente_frecuente:
                descuento = total * 0.05
                total -= descuento

            # Crear venta y aplicar cambios en la misma sesión
            venta = Venta(
                cliente_id=cliente_id,
                producto_id=producto_id,
                cantidad=cantidad,
                total=total,
                descuento=descuento,
            )
            session.add(venta)

            # Reducir stock
            producto.stock = producto.stock - cantidad

            # Incrementar compras solo si cliente identificado y no casual
            if cliente and not getattr(cliente, 'is_casual', False):
                cliente.compras_totales = (cliente.compras_totales or 0) + 1

            session.commit()

            mensaje = "Venta realizada exitosamente"
            if es_cliente_frecuente:
                mensaje += " 💎 ¡Descuento de cliente frecuente aplicado!"
            logger.info("Venta creada: cliente=%s producto=%s cantidad=%s", cliente_id, producto_id, cantidad)
            return True, mensaje

        except Exception as e:
            session.rollback()
            logger.exception("Error realizando venta")
            return False, f"Error: {str(e)}"
        finally:
            session.close()

    @staticmethod
    def listar():
        """Lista todas las ventas con datos relacionados cargados"""
        session = get_session()
        try:
            ventas = session.query(Venta).options(
                joinedload(Venta.cliente),
                joinedload(Venta.producto)
            ).all()
            return ventas
        except Exception:
            logger.exception("Error listando ventas")
            return []
        finally:
            session.close()

    @staticmethod
    def buscar(venta_id) -> Optional[Venta]:
        """Busca una venta por ID"""
        session = get_session()
        try:
            return session.query(Venta).filter_by(id=venta_id).first()
        except Exception:
            logger.exception("Error buscando venta %s", venta_id)
            return None
        finally:
            session.close()