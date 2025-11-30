from managers.producto_manager import ProductoManager
from managers.cliente_manager import ClienteManager
from managers.venta_manager import VentaManager

# Buscar un producto disponible
productos = ProductoManager.listar()
if not productos:
    print('No hay productos para probar')
    raise SystemExit(1)
prod = productos[0]
print('Producto inicial:', prod.id, prod.nombre, 'stock=', prod.stock)

# Crear cliente de prueba (si no existe)
ok, msg = ClienteManager.crear('Test Quick', 'test.quick@example.com', '123')
print('Crear cliente prueba:', ok, msg)
# Buscar cliente recien creado
clientes = ClienteManager.listar()
cliente = next((c for c in clientes if c.email == 'test.quick@example.com'), None)

# Intentar venta anónima (venta rápida)
print('\n== Venta rápida (anónima) ==')
ok, msg = VentaManager.realizar_venta(None, prod.id, 1)
print('Venta rápida resultado:', ok, msg)
prod_after = ProductoManager.buscar(prod.id)
print('Stock después venta rápida:', prod_after.stock if prod_after else 'N/A')

# Intentar venta con cliente identificado
print('\n== Venta con cliente identificado ==')
if cliente:
    ok2, msg2 = VentaManager.realizar_venta(cliente.id, prod.id, 1)
    print('Venta con cliente resultado:', ok2, msg2)
    prod_after2 = ProductoManager.buscar(prod.id)
    cli_after = ClienteManager.buscar(cliente.id)
    print('Stock después venta cliente:', prod_after2.stock if prod_after2 else 'N/A')
    print('Compras totales cliente después:', cli_after.compras_totales if cli_after else 'N/A')
else:
    print('No se encontró cliente de prueba, se omitió la segunda prueba')
