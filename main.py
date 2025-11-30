from config.database import init_db
from typing import Any


def _is_nonneg_float(value: str) -> bool:
    try:
        return float(value) >= 0
    except Exception:
        return False


def _is_nonneg_int(value: str) -> bool:
    try:
        return int(value) >= 0
    except Exception:
        return False


def _is_nonneg_float_or_empty(value: str) -> bool:
    return value == "" or _is_nonneg_float(value)


def _is_nonneg_int_or_empty(value: str) -> bool:
    return value == "" or _is_nonneg_int(value)
from interfaces.consola.ui import default_ui
from interfaces.consola.visuals import default_visuals
from managers import ClienteManager, ProductoManager, VentaManager
from reports.report_manager import ReportManager
from reports.exportador import Exportador
from demo.demo_data import DemoData
from InquirerPy import inquirer
class Application:
    """Aplicación principal orientada a objetos.-------------------------------------------------------------------------------------------------"""

    def __init__(
        self,
        ui=default_ui,
        visuals=default_visuals,
        cliente_manager=ClienteManager,
        producto_manager=ProductoManager,
        venta_manager=VentaManager,
        report_manager=ReportManager,
        exportador=Exportador,
        demo_data=DemoData,
    ) -> None:
        self.ui = ui
        self.visuals = visuals
        self.cliente_manager = cliente_manager
        self.producto_manager = producto_manager
        self.venta_manager = venta_manager
        self.report_manager = report_manager
        self.exportador = exportador
        self.demo_data = demo_data

    def gestionar_clientes(self) -> None:
        while True:
            self.ui.limpiar_pantalla()
            print("\n👥 GESTIÓN DE CLIENTES\n")

            opcion = self.ui.menu_clientes()

            if opcion == "listar":
                clientes = self.cliente_manager.listar()
                self.visuals.mostrar_tabla_clientes(clientes)
                self.ui.pausar()

            elif opcion == "crear":
                print("\n➕ Crear Nuevo Cliente\n")
                nombre = self.ui.prompt_nombre("Nombre completo:")
                if nombre is None:
                    continue
                email = self.ui.prompt_email("Email:")
                if email is None:
                    continue
                telefono = self.ui.prompt_telefono("Teléfono:")

                exito, msg = self.cliente_manager.crear(nombre, email, telefono)
                print(f"\n{'✅' if exito else '❌'} {msg}")
                self.ui.pausar()

            elif opcion == "actualizar":
                clientes = self.cliente_manager.listar()
                self.visuals.mostrar_tabla_clientes(clientes)

                cliente_id = self.ui.seleccionar_cliente(clientes)
                if cliente_id:
                    print("\n✏️ Actualizar Cliente (dejar vacío para mantener)")
                    nombre = self.ui.prompt_nombre("Nuevo nombre:", default="")
                    email = self.ui.prompt_email("Nuevo email:", default="")
                    telefono = self.ui.prompt_telefono("Nuevo teléfono:", default="")

                    datos = {}
                    if nombre:
                        datos['nombre'] = nombre
                    if email:
                        datos['email'] = email
                    if telefono:
                        datos['telefono'] = telefono

                    if datos:
                        exito, msg = self.cliente_manager.actualizar(cliente_id, **datos)
                        print(f"\n{'✅' if exito else '❌'} {msg}")
                    self.ui.pausar()

            elif opcion == "eliminar":
                clientes = self.cliente_manager.listar()
                self.visuals.mostrar_tabla_clientes(clientes)

                cliente_id = self.ui.seleccionar_cliente(clientes)
                if cliente_id and self.ui.confirmar("¿Estás seguro de eliminar este cliente?"):
                    exito, msg = self.cliente_manager.eliminar(cliente_id)
                    print(f"\n{'✅' if exito else '❌'} {msg}")
                    self.ui.pausar()

            elif opcion == "volver":
                break

    def gestionar_productos(self) -> None:
        while True:
            self.ui.limpiar_pantalla()
            print("\n📦 GESTIÓN DE PRODUCTOS\n")

            opcion = self.ui.menu_productos()

            if opcion == "listar":
                productos = self.producto_manager.listar()
                self.visuals.mostrar_tabla_productos(productos)
                self.ui.pausar()

            elif opcion == "crear":
                print("\n➕ Crear Nuevo Producto\n")
                nombre = inquirer.text(message="Nombre del producto:").execute()
                precio = float(inquirer.text(message="Precio:", validate=_is_nonneg_float).execute())
                stock = int(inquirer.text(message="Stock inicial:", validate=_is_nonneg_int).execute())
                categoria = inquirer.text(message="Categoría:", default="General").execute()

                exito, msg = self.producto_manager.crear(nombre, precio, stock, categoria)
                print(f"\n{'✅' if exito else '❌'} {msg}")
                self.ui.pausar()

            elif opcion == "actualizar":
                productos = self.producto_manager.listar()
                self.visuals.mostrar_tabla_productos(productos)

                producto_id = self.ui.seleccionar_producto(productos)
                if producto_id:
                    print("\n✏️ Actualizar Producto (dejar vacío para mantener)")
                    nombre = inquirer.text(message="Nuevo nombre:", default="").execute()
                    precio_str = inquirer.text(message="Nuevo precio:", default="", validate=_is_nonneg_float_or_empty).execute()
                    stock_str = inquirer.text(message="Nuevo stock:", default="", validate=_is_nonneg_int_or_empty).execute()
                    categoria = inquirer.text(message="Nueva categoría:", default="").execute()

                    datos = {}
                    if nombre:
                        datos['nombre'] = nombre
                    if precio_str:
                        datos['precio'] = float(precio_str)
                    if stock_str:
                        datos['stock'] = int(stock_str)
                    if categoria:
                        datos['categoria'] = categoria

                    if datos:
                        exito, msg = self.producto_manager.actualizar(producto_id, **datos)
                        print(f"\n{'✅' if exito else '❌'} {msg}")
                    self.ui.pausar()

            elif opcion == "eliminar":
                productos = self.producto_manager.listar()
                self.visuals.mostrar_tabla_productos(productos)

                producto_id = self.ui.seleccionar_producto(productos)
                if producto_id and self.ui.confirmar("¿Estás seguro de eliminar este producto?"):
                    exito, msg = self.producto_manager.eliminar(producto_id)
                    print(f"\n{'✅' if exito else '❌'} {msg}")
                    self.ui.pausar()

            elif opcion == "alertas":
                productos = self.producto_manager.productos_bajo_stock()
                self.visuals.mostrar_alertas_stock(productos)
                self.ui.pausar()

            elif opcion == "volver":
                break

    def realizar_venta(self) -> None:
        try:
            self.ui.limpiar_pantalla()
            print("\n💰 REALIZAR VENTA\n")

            # Preguntar si es venta rápida (sin cliente identificado)
            venta_rapida = self.ui.confirmar("¿Venta rápida sin cliente identificado?")
            cliente_id = None
            if not venta_rapida:
                clientes = self.cliente_manager.listar()
                print("Paso 1: Seleccionar Cliente")
                self.visuals.mostrar_tabla_clientes(clientes)
                cliente_id = self.ui.seleccionar_cliente(clientes)

                if not cliente_id:
                    return

            self.ui.limpiar_pantalla()
            productos = self.producto_manager.listar()
            print("Paso 2: Seleccionar Producto")
            self.visuals.mostrar_tabla_productos(productos)
            producto_id = self.ui.seleccionar_producto(productos)

            if not producto_id:
                return

            # Validar producto existe
            producto = self.producto_manager.buscar(producto_id)
            if not producto:
                print("❌ Producto no encontrado")
                self.ui.pausar()
                return

            # Validar y obtener cantidad con error handling
            try:
                cantidad = int(inquirer.text(
                    message=f"Cantidad (disponible: {producto.stock}):",
                    validate=lambda x: x.isdigit() and int(x) > 0
                ).execute())
            except (ValueError, TypeError, AttributeError):
                print("❌ Cantidad inválida")
                self.ui.pausar()
                return

            # VALIDAR STOCK ANTES DE INTENTAR VENTA
            if cantidad > producto.stock:
                print(f"❌ Stock insuficiente. Disponible: {producto.stock}")
                self.ui.pausar()
                return

            total_previo = producto.precio * cantidad
            cliente = None
            if cliente_id:
                cliente = self.cliente_manager.buscar(cliente_id)
                if not cliente:
                    print("❌ Cliente no encontrado")
                    self.ui.pausar()
                    return

            print(f"\n📝 Resumen de la venta:")
            if cliente:
                print(f"   Cliente: {cliente.nombre}")
            else:
                print(f"   Cliente: (Anónimo)")
            print(f"   Producto: {producto.nombre}")
            print(f"   Cantidad: {cantidad}")
            print(f"   Total estimado: ${total_previo:.2f}")
            if cliente and (cliente.compras_totales or 0) >= 3:
                print(f"   💎 Cliente frecuente: -5% de descuento")

            if self.ui.confirmar("\n¿Confirmar venta?"):
                exito, msg = self.venta_manager.realizar_venta(cliente_id, producto_id, cantidad)
                print(f"\n{'✅' if exito else '❌'} {msg}")
                self.ui.pausar()
        except KeyboardInterrupt:
            print("\n⚠️  Venta cancelada por el usuario")
            self.ui.pausar()
        except Exception as e:
            print(f"\n❌ Error inesperado durante la venta: {str(e)}")
            self.ui.pausar()

    def mostrar_reportes(self) -> None:
        while True:
            self.ui.limpiar_pantalla()
            print("\n📊 REPORTES Y ESTADÍSTICAS\n")

            opcion = self.ui.menu_reportes()

            if opcion == "diario":
                reporte = self.report_manager.reporte_diario()
                print("\n📅 REPORTE DIARIO\n")
                print(f"Total de ventas: {reporte['total_ventas']}")
                print(f"Ingresos: ${reporte['ingresos']:.2f}")
                print(f"Descuentos aplicados: ${reporte['descuentos']:.2f}")
                if reporte['ventas']:
                    print("\nDetalle de ventas:")
                    self.visuals.mostrar_tabla_ventas(reporte['ventas'])
                self.ui.pausar()

            elif opcion == "mensual":
                reporte = self.report_manager.reporte_mensual()
                print("\n📆 REPORTE MENSUAL\n")
                print(f"Total de ventas: {reporte['total_ventas']}")
                print(f"Ingresos: ${reporte['ingresos']:.2f}")
                print(f"Descuentos aplicados: ${reporte['descuentos']:.2f}")
                if reporte['producto_mas_vendido']:
                    print(f"\n🏆 Producto más vendido:")
                    print(f"   {reporte['producto_mas_vendido']['nombre']} ({reporte['producto_mas_vendido']['cantidad']} unidades)")
                if reporte['ventas']:
                    print("\nDetalle de ventas:")
                    self.visuals.mostrar_tabla_ventas(reporte['ventas'])
                self.ui.pausar()

            elif opcion == "alertas":
                productos = self.report_manager.alertas_stock_bajo()
                self.visuals.mostrar_alertas_stock(productos)
                self.ui.pausar()

            elif opcion == "exportar_pdf":
                ventas = self.venta_manager.listar()
                if ventas:
                    nombre = self.exportador.exportar_pdf(ventas, 'ventas')
                    print(f"\n✅ Reporte exportado: {nombre}")
                else:
                    print("\n❌ No hay datos para exportar")
                self.ui.pausar()

            elif opcion == "exportar_excel":
                ventas = self.venta_manager.listar()
                if ventas:
                    nombre = self.exportador.exportar_excel(ventas, 'ventas')
                    print(f"\n✅ Reporte exportado: {nombre}")
                else:
                    print("\n❌ No hay datos para exportar")
                self.ui.pausar()

            elif opcion == "volver":
                break

    def cargar_demo(self) -> None:
        self.ui.limpiar_pantalla()
        print("\n🧪 CARGAR DATOS DE DEMOSTRACIÓN\n")

        if self.ui.confirmar("¿Cargar datos de prueba en la base de datos?"):
            print("\nCargando datos...")
            resultados = self.demo_data.cargar_datos()

            print(f"\n✅ Datos cargados exitosamente:")
            print(f"   👥 Clientes: {resultados['clientes']}")
            print(f"   📦 Productos: {resultados['productos']}")
            print(f"   💰 Ventas: {resultados['ventas']}")

            if resultados['errores']:
                print(f"\n⚠️ Errores encontrados:")
                for error in resultados['errores']:
                    print(f"   - {error}")

            self.ui.pausar()

    def run(self) -> None:
        init_db()
        while True:
            opcion = self.ui.menu_principal()

            if opcion == "clientes":
                self.gestionar_clientes()

            elif opcion == "productos":
                self.gestionar_productos()

            elif opcion == "ventas":
                self.realizar_venta()

            elif opcion == "reportes":
                self.mostrar_reportes()

            #elif opcion == "demo":
            #    self.cargar_demo()

            elif opcion == "salir":
                self.ui.limpiar_pantalla()
                print("\n¡Gracias por usar el Sistema de Gestión! \n")
                break


def main() -> None:
    app = Application()
    app.run()


if __name__ == "__main__":
    main()