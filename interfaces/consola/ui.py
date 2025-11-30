import os
from InquirerPy import inquirer
from InquirerPy.base.control import Choice
from typing import Protocol, Optional, List, Any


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


class ConsoleUI:
    """Interfaz de consola orientada a objetos.

    Métodos proporcionan los mismos comportamientos que las funciones
    previas pero agrupadas en una clase para facilitar pruebas e inyección.
    """

    def __init__(self, inquirer_module=inquirer):
        self.inquirer = inquirer_module

    def limpiar_pantalla(self) -> None:
        """Limpia la pantalla de la consola."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def mostrar_logo(self) -> None:
        """Muestra el logo del sistema."""
        print("""
    ╔═══════════════════════════════════════╗
    ║      SISTEMA DE GESTIÓN EMPRESARIAL   ║
    ╚═══════════════════════════════════════╝
    
""")

    def _safe_execute(self, prompt) -> Optional[Any]:
        try:
            return prompt.execute()
        except (KeyboardInterrupt, EOFError):
            print("\nInterrumpido por el usuario.")
            return None

    # Validadores reutilizables para InquirerPy (devuelven bool)
    @staticmethod
    def is_nonneg_float(value: str) -> bool:
        try:
            return float(value) >= 0
        except Exception:
            return False

    @staticmethod
    def is_nonneg_int(value: str) -> bool:
        try:
            return int(value) >= 0
        except Exception:
            return False

    @staticmethod
    def is_nonneg_float_or_empty(value: str) -> bool:
        return value == "" or ConsoleUI.is_nonneg_float(value)

    @staticmethod
    def is_nonneg_int_or_empty(value: str) -> bool:
        return value == "" or ConsoleUI.is_nonneg_int(value)

    # PROMPTS AUXILIARES con validación (útiles para llamar desde main o tests)
    def prompt_precio(self, message: str = "Precio:", default: str = "") -> Optional[str]:
        prompt = self.inquirer.text(message=message, default=default, validate=ConsoleUI.is_nonneg_float)
        return self._safe_execute(prompt)

    def prompt_stock(self, message: str = "Stock:", default: str = "") -> Optional[str]:
        prompt = self.inquirer.text(message=message, default=default, validate=ConsoleUI.is_nonneg_int)
        return self._safe_execute(prompt)

    # Prompts para clientes
    def prompt_nombre(self, message: str = "Nombre completo:", default: str = "") -> Optional[str]:
        def _v(x: str) -> bool:
            return bool(x and x.strip() and len(x.strip()) <= 100)

        prompt = self.inquirer.text(message=message, default=default, validate=_v)
        res = self._safe_execute(prompt)
        return None if res is None else res.strip()

    def prompt_email(self, message: str = "Email:", default: str = "") -> Optional[str]:
        def _v(x: str) -> bool:
            # validación simple: debe contener @ y ser razonable
            if not x or not x.strip():
                return False
            return ConsoleUI._is_valid_email(x)

        prompt = self.inquirer.text(message=message, default=default, validate=_v)
        res = self._safe_execute(prompt)
        return None if res is None else res.strip()

    def prompt_telefono(self, message: str = "Teléfono:", default: str = "") -> Optional[str]:
        def _v(x: str) -> bool:
            # permitir vacío o cumplir patrón simple
            if not x or not x.strip():
                return True
            return ConsoleUI._is_valid_telefono(x)

        prompt = self.inquirer.text(message=message, default=default, validate=_v)
        res = self._safe_execute(prompt)
        return None if res is None else res.strip()

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        try:
            pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
            return True if email and __import__('re').match(pattern, email.strip()) else False
        except Exception:
            return False

    @staticmethod
    def _is_valid_telefono(telefono: str) -> bool:
        try:
            pattern = r"^[0-9+\-\s()]{7,20}$"
            return True if telefono and __import__('re').match(pattern, telefono.strip()) else False
        except Exception:
            return False

    def menu_principal(self) -> Optional[str]:
        """Menú principal del sistema."""
        self.limpiar_pantalla()
        self.mostrar_logo()

        opciones = [
            Choice(value="clientes", name="👥 Gestión de Clientes"),
            Choice(value="productos", name="📦 Gestión de Productos"),
            Choice(value="ventas", name="💰 Realizar Venta"),
            Choice(value="reportes", name="📊 Reportes y Estadísticas"),
            Choice(value="salir", name="❌ Salir"),
        ]

        prompt = self.inquirer.select(
            message="Selecciona una opción:",
            choices=opciones,
            default=opciones[0],
        )
        return self._safe_execute(prompt)

    def menu_clientes(self) -> Optional[str]:
        """Menú de gestión de clientes."""
        opciones = [
            Choice(value="listar", name="📋 Ver todos los clientes"),
            Choice(value="crear", name="➕ Crear nuevo cliente"),
            Choice(value="actualizar", name="✏️ Actualizar cliente"),
            Choice(value="eliminar", name="🗑️ Eliminar cliente"),
            Choice(value="volver", name="⬅️ Volver al menú principal"),
        ]

        prompt = self.inquirer.select(message="Gestión de Clientes:", choices=opciones)
        return self._safe_execute(prompt)

    def menu_productos(self) -> Optional[str]:
        """Menú de gestión de productos."""
        opciones = [
            Choice(value="listar", name="📋 Ver todos los productos"),
            Choice(value="crear", name="➕ Crear nuevo producto"),
            Choice(value="actualizar", name="✏️ Actualizar producto"),
            Choice(value="eliminar", name="🗑️ Eliminar producto"),
            Choice(value="alertas", name="⚠️ Ver alertas de stock bajo"),
            Choice(value="volver", name="⬅️ Volver al menú principal"),
        ]

        prompt = self.inquirer.select(message="Gestión de Productos:", choices=opciones)
        return self._safe_execute(prompt)

    def menu_reportes(self) -> Optional[str]:
        """Menú de reportes."""
        opciones = [
            Choice(value="diario", name="📅 Reporte Diario"),
            Choice(value="mensual", name="📆 Reporte Mensual"),
            Choice(value="alertas", name="⚠️ Alertas de Stock Bajo"),
            Choice(value="exportar_pdf", name="📄 Exportar a PDF"),
            Choice(value="exportar_excel", name="📊 Exportar a Excel"),
            Choice(value="volver", name="⬅️ Volver al menú principal"),
        ]

        prompt = self.inquirer.select(message="Reportes y Estadísticas:", choices=opciones)
        return self._safe_execute(prompt)

    def seleccionar_cliente(self, clientes: List[ClienteProtocol]) -> Optional[Any]:
        """Permite seleccionar un cliente de una lista."""
        if not clientes:
            print("❌ No hay clientes disponibles")
            self.pausar()
            return None

        opciones = [Choice(value=c.id, name=f"{c.nombre} - {c.email}") for c in clientes]
        opciones.append(Choice(value=None, name="⬅️ Cancelar"))
        prompt = self.inquirer.select(message="Selecciona un cliente:", choices=opciones)
        return self._safe_execute(prompt)

    def seleccionar_producto(self, productos: List[ProductoProtocol]) -> Optional[Any]:
        """Permite seleccionar un producto de una lista."""
        if not productos:
            print("❌ No hay productos disponibles")
            self.pausar()
            return None

        opciones = [
            Choice(value=p.id, name=f"{p.nombre} - ${p.precio:.2f} (Stock: {p.stock})")
            for p in productos
        ]
        opciones.append(Choice(value=None, name="⬅️ Cancelar"))
        prompt = self.inquirer.select(message="Selecciona un producto:", choices=opciones)
        return self._safe_execute(prompt)

    def confirmar(self, mensaje: str) -> Optional[bool]:
        """Solicita confirmación al usuario."""
        prompt = self.inquirer.confirm(message=mensaje, default=False)
        return self._safe_execute(prompt)

    def pausar(self) -> None:
        """Pausa hasta que el usuario presione Enter."""
        try:
            input("\n✓ Presiona Enter para continuar...")
        except (KeyboardInterrupt, EOFError):
            print("\nInterrumpido por el usuario.")


# instancia por conveniencia
default_ui = ConsoleUI()


# Wrappers de compatibilidad con la API procedural antigua
def limpiar_pantalla() -> None:
    return default_ui.limpiar_pantalla()


def mostrar_logo() -> None:
    return default_ui.mostrar_logo()


def menu_principal() -> Optional[str]:
    return default_ui.menu_principal()


def menu_clientes() -> Optional[str]:
    return default_ui.menu_clientes()


def menu_productos() -> Optional[str]:
    return default_ui.menu_productos()


def menu_reportes() -> Optional[str]:
    return default_ui.menu_reportes()


def seleccionar_cliente(clientes: List[ClienteProtocol]) -> Optional[Any]:
    return default_ui.seleccionar_cliente(clientes)


def seleccionar_producto(productos: List[ProductoProtocol]) -> Optional[Any]:
    return default_ui.seleccionar_producto(productos)


def confirmar(mensaje: str) -> Optional[bool]:
    return default_ui.confirmar(mensaje)


def pausar() -> None:
    return default_ui.pausar()