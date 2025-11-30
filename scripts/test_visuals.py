from datetime import datetime
from interfaces.consola.visuals import default_visuals


class ClienteMock:
    def __init__(self, id, nombre, email, telefono, compras_totales):
        self.id = id
        self.nombre = nombre
        self.email = email
        self.telefono = telefono
        self.compras_totales = compras_totales


class ProductoMock:
    def __init__(self, id, nombre, precio, stock, categoria):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria


class VentaMock:
    def __init__(self, id, cliente, producto, cantidad, total, descuento, fecha):
        self.id = id
        self.cliente = cliente
        self.producto = producto
        self.cantidad = cantidad
        self.total = total
        self.descuento = descuento
        self.fecha = fecha


if __name__ == '__main__':
    clientes = [
        ClienteMock(1, 'Ana Pérez', 'ana@example.com', '555-1111', 0),
        ClienteMock(2, 'Luis Gómez', 'luis@example.com', None, 4),
    ]

    productos = [
        ProductoMock(1, 'Tornillos', 0.15, 50, 'Ferretería'),
        ProductoMock(2, 'Taladro', 79.99, 3, 'Herramientas'),
    ]

    ventas = [
        VentaMock(1, clientes[0], productos[0], 10, 1.5, 0.0, datetime.now()),
        VentaMock(2, clientes[1], productos[1], 1, 79.99, 4.0, datetime.now()),
    ]

    print('\n=== Tabla Clientes ===')
    default_visuals.mostrar_tabla_clientes(clientes)

    print('\n=== Tabla Productos ===')
    default_visuals.mostrar_tabla_productos(productos)

    print('\n=== Alertas de Stock ===')
    low = [p for p in productos if p.stock <= default_visuals.LOW_STOCK_THRESHOLD]
    default_visuals.mostrar_alertas_stock(low)

    print('\n=== Tabla Ventas ===')
    default_visuals.mostrar_tabla_ventas(ventas)
