from tabulate import tabulate
from datetime import datetime
from typing import Protocol, Optional, List, Any, Tuple


class ClienteProtocol(Protocol):
    id: Any
    nombre: str
    email: str
    telefono: Optional[str]
    compras_totales: int


class ProductoProtocol(Protocol):
    id: Any
    nombre: str
    precio: float
    stock: int
    categoria: Optional[str]


class VentaProtocol(Protocol):
    id: Any
    cliente: Optional[ClienteProtocol]
    producto: Optional[ProductoProtocol]
    cantidad: int
    total: float
    descuento: float
    fecha: Optional[datetime]


class Visuals:
    """Clase para mostrar tablas y alertas en consola.

    Extrae la generación de datos en helpers para facilitar pruebas.
    """

    LOW_STOCK_THRESHOLD = 10
    CRITICAL_STOCK_THRESHOLD = 5

    def _build_clientes_table(self, clientes: List[ClienteProtocol]) -> Tuple[List[str], List[List[Any]]]:
        headers = ["ID", "Nombre", "Email", "Teléfono", "Compras", "Tipo"]
        datos: List[List[Any]] = []
        for c in clientes:
            datos.append([
                c.id,
                c.nombre,
                c.email,
                c.telefono or "N/A",
                c.compras_totales,
                "💎 Frecuente" if c.compras_totales >= 3 else "Regular",
            ])
        return headers, datos

    def mostrar_tabla_clientes(self, clientes: List[ClienteProtocol]) -> None:
        """Muestra una tabla de clientes."""
        headers, datos = self._build_clientes_table(clientes)
        if not datos:
            print("❌ No hay clientes registrados")
            return
        print("\n" + tabulate(datos, headers=headers, tablefmt="fancy_grid"))
        print(f"\n📊 Total de clientes: {len(clientes)}")

    def _build_productos_table(self, productos: List[ProductoProtocol]) -> Tuple[List[str], List[List[Any]]]:
        headers = ["ID", "Nombre", "Precio", "Stock", "Estado", "Categoría"]
        datos: List[List[Any]] = []
        for p in productos:
            estado = "⚠️ Bajo" if p.stock <= self.LOW_STOCK_THRESHOLD else "✅ OK"
            datos.append([p.id, p.nombre, f"${p.precio:.2f}", p.stock, estado, p.categoria])
        return headers, datos

    def mostrar_tabla_productos(self, productos: List[ProductoProtocol]) -> None:
        """Muestra una tabla de productos."""
        headers, datos = self._build_productos_table(productos)
        if not datos:
            print("❌ No hay productos registrados")
            return
        print("\n" + tabulate(datos, headers=headers, tablefmt="fancy_grid"))
        print(f"\n📦 Total de productos: {len(productos)}")

    def _build_ventas_table(self, ventas: List[VentaProtocol]) -> Tuple[List[str], List[List[Any]]]:
        headers = ["ID", "Cliente", "Producto", "Cant.", "Total", "Desc.", "Fecha"]
        datos: List[List[Any]] = []
        for v in ventas:
            fecha = v.fecha.strftime("%d/%m/%Y %H:%M") if v.fecha else "N/A"
            descuento_txt = f"${v.descuento:.2f}" if v.descuento > 0 else "-"
            datos.append([
                v.id,
                v.cliente.nombre if v.cliente else "N/A",
                v.producto.nombre if v.producto else "N/A",
                v.cantidad,
                f"${v.total:.2f}",
                descuento_txt,
                fecha,
            ])
        return headers, datos

    def mostrar_tabla_ventas(self, ventas: List[VentaProtocol]) -> None:
        """Muestra una tabla de ventas."""
        headers, datos = self._build_ventas_table(ventas)
        if not datos:
            print("❌ No hay ventas registradas")
            return
        print("\n" + tabulate(datos, headers=headers, tablefmt="fancy_grid"))
        print(f"\n💰 Total de ventas: {len(ventas)}")
        try:
            total_ingresos = sum(v.total for v in ventas)
        except Exception:
            total_ingresos = 0.0
        print(f"💵 Ingresos totales: ${total_ingresos:.2f}")

    def _build_alertas_stock_table(self, productos: List[ProductoProtocol]) -> Tuple[List[str], List[List[Any]]]:
        headers = ["ID", "Producto", "Stock", "Nivel", "Categoría"]
        datos: List[List[Any]] = []
        for p in productos:
            nivel = "🔴 Crítico" if p.stock <= self.CRITICAL_STOCK_THRESHOLD else "🟡 Bajo"
            datos.append([p.id, p.nombre, p.stock, nivel, p.categoria])
        return headers, datos

    def mostrar_alertas_stock(self, productos: List[ProductoProtocol]) -> None:
        """Muestra productos con stock bajo."""
        headers, datos = self._build_alertas_stock_table(productos)
        if not datos:
            print("✅ No hay productos con stock bajo")
            return
        print("\n⚠️ ALERTAS DE STOCK BAJO\n")
        print(tabulate(datos, headers=headers, tablefmt="fancy_grid"))


# instancia por conveniencia
default_visuals = Visuals()