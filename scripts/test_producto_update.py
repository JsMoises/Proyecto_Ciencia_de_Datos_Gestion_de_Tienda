from managers.producto_manager import ProductoManager

prods = ProductoManager.listar()
if not prods:
    print('No hay productos para probar.')
else:
    p = prods[0]
    print('Usando producto id=', p.id, 'nombre=', p.nombre, 'stock=', getattr(p,'stock',None), 'precio=', getattr(p,'precio',None))
    ok,msg = ProductoManager.actualizar(p.id, precio=-10)
    print('Intento actualizar precio negativo ->', ok, msg)
    ok2,msg2 = ProductoManager.actualizar(p.id, stock=-5)
    print('Intento actualizar stock negativo ->', ok2, msg2)
    ok3,msg3 = ProductoManager.actualizar(p.id, precio='not-a-number')
    print('Intento actualizar precio no numérico ->', ok3, msg3)
    ok4,msg4 = ProductoManager.actualizar(p.id, stock='not-a-number')
    print('Intento actualizar stock no numérico ->', ok4, msg4)
    # mostrar valores finales
    p_after = ProductoManager.buscar(p.id)
    print('Valores finales del producto:', p_after.id, p_after.nombre, p_after.precio, p_after.stock)
