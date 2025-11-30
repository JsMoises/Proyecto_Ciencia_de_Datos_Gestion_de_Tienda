from managers.cliente_manager import ClienteManager
from managers.producto_manager import ProductoManager
from managers.venta_manager import VentaManager


def run_tests():
    results = []

    print('\n=== Prueba: Crear cliente inválido (nombre vacío) ===')
    ok, msg = ClienteManager.crear('', 'test@example.com', '123')
    results.append(('cliente_invalido_nombre', ok, msg))
    print('Resultado:', ok, msg)

    print('\n=== Prueba: Crear cliente inválido (email inválido) ===')
    ok, msg = ClienteManager.crear('Test', 'invalid-email', '123')
    results.append(('cliente_invalido_email', ok, msg))
    print('Resultado:', ok, msg)

    print('\n=== Prueba: Crear cliente válido ===')
    ok, msg = ClienteManager.crear('Test User', 'test.user@example.com', '555-0000')
    results.append(('cliente_valido', ok, msg))
    print('Resultado:', ok, msg)

    # Crear producto inválido
    print('\n=== Prueba: Crear producto inválido (precio negativo) ===')
    ok, msg = ProductoManager.crear('Articulo', -5.0, 10, 'General')
    results.append(('producto_invalido_precio', ok, msg))
    print('Resultado:', ok, msg)

    print('\n=== Prueba: Crear producto inválido (stock no numérico) ===')
    ok, msg = ProductoManager.crear('Articulo2', 10.0, 'no-number', 'General')
    results.append(('producto_invalido_stock', ok, msg))
    print('Resultado:', ok, msg)

    print('\n=== Prueba: Crear producto válido ===')
    ok, msg = ProductoManager.crear('Martillo', 25.5, 5, 'Herramientas')
    results.append(('producto_valido', ok, msg))
    print('Resultado:', ok, msg)

    # Obtener IDs de últimos creados (simple: listar y buscar por nombre)
    productos = ProductoManager.listar()
    producto = next((p for p in productos if p.nombre == 'Martillo'), None)
    clientes = ClienteManager.listar()
    cliente = next((c for c in clientes if c.email == 'test.user@example.com'), None)

    if not producto or not cliente:
        print('\nNo se encontraron cliente/producto creados. Abortando pruebas de venta.')
        return results

    print('\n=== Prueba: Intentar venta con stock insuficiente (cantidad 10) ===')
    ok, msg = VentaManager.realizar_venta(cliente.id, producto.id, 10)
    results.append(('venta_insuficiente_stock', ok, msg))
    print('Resultado:', ok, msg)

    print('\n=== Prueba: Venta válida (cantidad 2) ===')
    ok, msg = VentaManager.realizar_venta(cliente.id, producto.id, 2)
    results.append(('venta_valida', ok, msg))
    print('Resultado:', ok, msg)

    # Verificar stock y compras
    prod_after = ProductoManager.buscar(producto.id)
    cli_after = ClienteManager.buscar(cliente.id)
    ventas = VentaManager.listar()
    venta_match = [v for v in ventas if v.cliente and v.cliente.id == cliente.id and v.producto and v.producto.id == producto.id]

    print('\nEstado después de la venta:')
    print('Stock producto (antes 5) ahora:', prod_after.stock if prod_after else 'N/A')
    print('Compras totales cliente (antes 0) ahora:', cli_after.compras_totales if cli_after else 'N/A')
    print('Total ventas registradas:', len(ventas))

    results.append(('stock_after', prod_after.stock if prod_after else None))
    results.append(('compras_after', cli_after.compras_totales if cli_after else None))
    results.append(('ventas_count', len(ventas)))

    return results


if __name__ == '__main__':
    r = run_tests()
    print('\n=== Resumen de resultados ===')
    for item in r:
        print(item)
