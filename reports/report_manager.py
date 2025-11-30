from datetime import datetime, timedelta
from config.database import get_session
from modelos.venta import Venta
from modelos.producto import Producto
from sqlalchemy import func
from sqlalchemy.orm import joinedload

class ReportManager:
    
    @staticmethod
    def reporte_diario():
        """Genera reporte de ventas del día"""
        session = get_session()
        try:
            hoy = datetime.now().date()
            ventas = session.query(Venta).options(
                joinedload(Venta.cliente),
                joinedload(Venta.producto)
            ).filter(
                func.date(Venta.fecha) == hoy
            ).all()
            
            if not ventas:
                return {
                    'ventas': [],
                    'total_ventas': 0,
                    'ingresos': 0,
                    'descuentos': 0
                }
            
            return {
                'ventas': ventas,
                'total_ventas': len(ventas),
                'ingresos': sum(v.total for v in ventas),
                'descuentos': sum(v.descuento for v in ventas)
            }
        finally:
            session.close()
    
    @staticmethod
    def reporte_mensual():
        """Genera reporte de ventas del mes actual"""
        session = get_session()
        try:
            hoy = datetime.now()
            inicio_mes = hoy.replace(day=1)
            
            ventas = session.query(Venta).options(
                joinedload(Venta.cliente),
                joinedload(Venta.producto)
            ).filter(
                Venta.fecha >= inicio_mes
            ).all()
            
            if not ventas:
                return {
                    'ventas': [],
                    'total_ventas': 0,
                    'ingresos': 0,
                    'descuentos': 0,
                    'producto_mas_vendido': None
                }
            
            # Producto más vendido
            productos = {}
            for v in ventas:
                if v.producto_id in productos:
                    productos[v.producto_id]['cantidad'] += v.cantidad
                else:
                    productos[v.producto_id] = {
                        'nombre': v.producto.nombre if v.producto else 'N/A',
                        'cantidad': v.cantidad
                    }
            
            mas_vendido = max(productos.items(), key=lambda x: x[1]['cantidad']) if productos else None
            
            return {
                'ventas': ventas,
                'total_ventas': len(ventas),
                'ingresos': sum(v.total for v in ventas),
                'descuentos': sum(v.descuento for v in ventas),
                'producto_mas_vendido': mas_vendido[1] if mas_vendido else None
            }
        finally:
            session.close()
    
    @staticmethod
    def alertas_stock_bajo(limite=10):
        """Retorna productos con stock bajo"""
        session = get_session()
        try:
            productos = session.query(Producto).filter(Producto.stock <= limite).all()
            # Forzar carga de datos
            for p in productos:
                _ = p.nombre
            return productos
        finally:
            session.close()
    
    @staticmethod
    def resumen_estadistico():
        """Genera un resumen estadístico completo"""
        session = get_session()
        try:
            from modelos.cliente import Cliente
            
            total_clientes = session.query(Cliente).count()
            total_productos = session.query(Producto).count()
            total_ventas = session.query(Venta).count()
            ingresos_totales = session.query(func.sum(Venta.total)).scalar() or 0
            
            return {
                'total_clientes': total_clientes,
                'total_productos': total_productos,
                'total_ventas': total_ventas,
                'ingresos_totales': ingresos_totales
            }
        finally:
            session.close()