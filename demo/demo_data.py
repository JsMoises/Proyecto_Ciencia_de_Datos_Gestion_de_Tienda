from managers.cliente_manager import ClienteManager
from managers.producto_manager import ProductoManager
from managers.venta_manager import VentaManager

class DemoData:
    
    @staticmethod
    def cargar_datos():
        """Carga datos de demostración para tienda de mecánica"""
        resultados = {
            'clientes': 0,
            'productos': 0,
            'ventas': 0,
            'errores': []
        }
        
        # ============================================
        # CLIENTES (Mecánicos y talleres)
        # ============================================
        clientes = [
            ("Carlos Martínez", "carlos.martinez@taller.com", "555-0101"),
            ("Juan López Taller", "juan.lopez@taller.com", "555-0102"),
            ("José García Mecánico", "jose.garcia@taller.com", "555-0103"),
            ("Manuel Rodríguez", "manuel.rodriguez@taller.com", "555-0104"),
            ("Pedro Sánchez Taller", "pedro.sanchez@taller.com", "555-0105"),
        ]
        
        print("\n👥 Creando clientes...")
        for nombre, email, telefono in clientes:
            exito, msg = ClienteManager.crear(nombre, email, telefono)
            if exito:
                resultados['clientes'] += 1
                print(f"   ✅ {nombre}")
            else:
                resultados['errores'].append(f"Cliente {nombre}: {msg}")
                print(f"   ❌ {nombre}: {msg}")
        
        # ============================================
        # PRODUCTOS (Repuestos y accesorios)
        # ============================================
        productos = [
            # ACEITES Y LUBRICANTES
            ("Aceite Motor 5W-30", 35.99, 40, "Aceites"),
            ("Aceite Motor 10W-40", 32.50, 45, "Aceites"),
            ("Aceite Transmisión ATF", 28.99, 30, "Aceites"),
            ("Grasa Multipropósito", 12.50, 60, "Aceites"),
            
            # FILTROS
            ("Filtro Aceite Motor", 15.99, 80, "Filtros"),
            ("Filtro Aire Cabina", 22.50, 50, "Filtros"),
            ("Filtro Aire Motor", 18.99, 55, "Filtros"),
            ("Filtro Combustible", 24.99, 40, "Filtros"),
            
            # BATERÍAS
            ("Batería 12V 60Ah", 89.99, 15, "Baterías"),
            ("Batería 12V 75Ah", 105.50, 12, "Baterías"),
            ("Batería 12V 100Ah", 129.99, 8, "Baterías"),
            
            # PASTILLAS DE FRENO
            ("Pastillas Freno Delanteras", 45.99, 35, "Frenos"),
            ("Pastillas Freno Traseras", 38.50, 30, "Frenos"),
            ("Pastillas Freno Premium", 62.99, 20, "Frenos"),
            
            # NEUMÁTICOS
            ("Neumático 185/65 R14", 85.00, 10, "Neumáticos"),
            ("Neumático 195/55 R16", 95.50, 8, "Neumáticos"),
            ("Neumático 205/55 R17", 110.99, 6, "Neumáticos"),
            
            # CORREAS Y BANDAS
            ("Correa de Distribución", 55.99, 25, "Correas"),
            ("Correa de Serpentín", 32.50, 30, "Correas"),
            ("Banda de Alternador", 28.99, 35, "Correas"),
            
            # PASTILLAS Y DISCOS
            ("Disco de Freno Delantero", 62.99, 20, "Frenos"),
            ("Disco de Freno Trasero", 52.50, 22, "Frenos"),
            
            # LÍQUIDOS
            ("Refrigerante Motor", 18.99, 50, "Líquidos"),
            ("Líquido Frenos DOT 4", 22.50, 40, "Líquidos"),
            ("Windshield Washer", 8.99, 100, "Líquidos"),
            
            # HERRAMIENTAS PEQUEÑAS
            ("Juego Llaves Allen", 25.99, 45, "Herramientas"),
            ("Juego Puntas Destornillador", 15.50, 60, "Herramientas"),
            ("Llave Inglesa Ajustable", 12.99, 50, "Herramientas"),
        ]
        
        print("\n📦 Creando productos...")
        for nombre, precio, stock, categoria in productos:
            exito, msg = ProductoManager.crear(nombre, precio, stock, categoria)
            if exito:
                resultados['productos'] += 1
                print(f"   ✅ {nombre} - ${precio:.2f}")
            else:
                resultados['errores'].append(f"Producto {nombre}: {msg}")
                print(f"   ❌ {nombre}: {msg}")
        
        # ============================================
        # VENTAS (Compras realistas de mecánica)
        # ============================================
        # Formato: (cliente_id, producto_id, cantidad)
        ventas = [
            # Carlos Martínez (cliente 1)
            (1, 1, 2),   # 2x Aceite Motor 5W-30
            (1, 5, 3),   # 3x Filtro Aceite Motor
            (1, 12, 1),  # 1x Pastillas Freno Delanteras
            (1, 26, 2),  # 2x Refrigerante Motor
            
            # Juan López (cliente 2)
            (2, 2, 1),   # 1x Aceite Motor 10W-40
            (2, 7, 2),   # 2x Filtro Aire Motor
            (2, 23, 1),  # 1x Correa de Distribución
            
            # José García (cliente 3)
            (3, 9, 1),   # 1x Batería 12V 60Ah
            (3, 13, 1),  # 1x Pastillas Freno Traseras
            (3, 6, 2),   # 2x Filtro Aire Cabina
            (3, 15, 1),  # 1x Neumático 185/65 R14
            
            # Manuel Rodríguez (cliente 4)
            (4, 1, 3),   # 3x Aceite Motor 5W-30
            (4, 5, 2),   # 2x Filtro Aceite Motor
            (4, 25, 1),  # 1x Disco de Freno Delantero
            
            # Pedro Sánchez (cliente 5)
            (5, 3, 1),   # 1x Aceite Transmisión ATF
            (5, 12, 2),  # 2x Pastillas Freno Delanteras
            (5, 27, 1),  # 1x Líquido Frenos DOT 4
        ]
        
        print("\n💰 Creando ventas...")
        for cliente_id, producto_id, cantidad in ventas:
            exito, msg = VentaManager.realizar_venta(cliente_id, producto_id, cantidad)
            if exito:
                resultados['ventas'] += 1
                print(f"   ✅ Venta realizada")
            else:
                resultados['errores'].append(f"Venta: {msg}")
                print(f"   ❌ Error en venta: {msg}")
        
        return resultados