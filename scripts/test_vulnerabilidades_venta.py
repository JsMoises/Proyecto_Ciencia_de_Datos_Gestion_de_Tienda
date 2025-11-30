"""
Test de vulnerabilidades en venta rápida (sin cliente).
Prueba casos: cantidad > stock, cantidad inválida, sin producto, sin stock.
"""

from managers.producto_manager import ProductoManager
from managers.venta_manager import VentaManager

# Obtener un producto con stock
productos = ProductoManager.listar()
if not productos:
    print('No hay productos. Abortando.')
    raise SystemExit(1)

prod = productos[0]
print(f"\n📦 Usando producto: {prod.nombre}, Stock actual: {prod.stock}")

# Test 1: Cantidad > stock (debe rechazarse sin crash)
print("\n=== Test 1: Cantidad > Stock ===")
try:
    cantidad_alto = prod.stock + 10
    ok, msg = VentaManager.realizar_venta(None, prod.id, cantidad_alto)
    print(f"Resultado: {ok}, Mensaje: {msg}")
    if not ok and "Stock insuficiente" in msg:
        print("✅ Correctamente rechazado")
    else:
        print("❌ No debería permitir cantidad > stock")
except Exception as e:
    print(f"❌ Error no manejado: {e}")

# Test 2: Cantidad válida en venta rápida (debe funcionar)
print("\n=== Test 2: Cantidad válida (venta rápida) ===")
try:
    cantidad_ok = 1
    stock_antes = prod.stock
    ok, msg = VentaManager.realizar_venta(None, prod.id, cantidad_ok)
    print(f"Resultado: {ok}, Mensaje: {msg}")
    prod_after = ProductoManager.buscar(prod.id)
    if ok and prod_after.stock == stock_antes - cantidad_ok:
        print(f"✅ Venta correcta: stock {stock_antes} → {prod_after.stock}")
    else:
        print(f"❌ Stock no se redujo correctamente")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Cantidad = 0 (debe rechazarse)
print("\n=== Test 3: Cantidad = 0 ===")
try:
    ok, msg = VentaManager.realizar_venta(None, prod.id, 0)
    print(f"Resultado: {ok}, Mensaje: {msg}")
    if not ok:
        print("✅ Correctamente rechazado")
    else:
        print("❌ No debería permitir cantidad 0")
except Exception as e:
    print(f"❌ Error no manejado: {e}")

# Test 4: Cantidad negativa (debe rechazarse)
print("\n=== Test 4: Cantidad negativa ===")
try:
    ok, msg = VentaManager.realizar_venta(None, prod.id, -5)
    print(f"Resultado: {ok}, Mensaje: {msg}")
    if not ok:
        print("✅ Correctamente rechazado")
    else:
        print("❌ No debería permitir cantidad negativa")
except Exception as e:
    print(f"❌ Error no manejado: {e}")

# Test 5: Producto inválido
print("\n=== Test 5: Producto ID inválido ===")
try:
    ok, msg = VentaManager.realizar_venta(None, 99999, 1)
    print(f"Resultado: {ok}, Mensaje: {msg}")
    if not ok and "Producto" in msg:
        print("✅ Correctamente rechazado")
    else:
        print("❌ No debería permitir producto inválido")
except Exception as e:
    print(f"❌ Error no manejado: {e}")

# Test 6: Stock exacto (debe funcionar)
print("\n=== Test 6: Cantidad = stock exacto ===")
try:
    # Obtener stock actual
    prod_refresh = ProductoManager.buscar(prod.id)
    stock_actual = prod_refresh.stock
    if stock_actual > 0:
        ok, msg = VentaManager.realizar_venta(None, prod.id, stock_actual)
        print(f"Resultado: {ok}, Mensaje: {msg}")
        if ok:
            print("✅ Venta correcta con stock exacto")
        else:
            print(f"❌ Debería permitir: {msg}")
    else:
        print("⚠️  Stock insuficiente para este test")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n✅ Audit completado")
