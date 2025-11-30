import logging
import re
from typing import Optional, Tuple

from config.database import get_session
from sqlalchemy.exc import IntegrityError
from modelos.cliente import Cliente

logger = logging.getLogger(__name__)


class ClienteManager:

    @staticmethod
    def crear(nombre: str, email: str, telefono: Optional[str]) -> Tuple[bool, str]:
        """Crea un nuevo cliente.

        Valida entrada mínima antes de persistir. Comprueba existencia previa
        del email para evitar IntegrityError y devolver un mensaje amigable.
        """
        if not nombre or not nombre.strip():
            return False, "Nombre inválido"

        # Normalizar y validar email
        if not isinstance(email, str):
            return False, "Email inválido"
        email_norm = email.strip().lower()
        if not ClienteManager._is_valid_email(email_norm):
            return False, "Email inválido"

        # Comprobar existencia previa por email
        session = get_session()
        try:
            existente = session.query(Cliente).filter(Cliente.email == email_norm).first()
            if existente:
                return False, "Email ya registrado"
            # Validar longitud de nombre y teléfono
            nombre_clean = nombre.strip()
            if len(nombre_clean) > 100:
                return False, "Nombre demasiado largo (máx. 100 caracteres)"
            if telefono is not None and isinstance(telefono, str) and telefono.strip() and len(telefono.strip()) > 20:
                return False, "Teléfono demasiado largo (máx. 20 caracteres)"

            cliente = Cliente(nombre=nombre_clean, email=email_norm, telefono=(telefono.strip() if isinstance(telefono, str) and telefono.strip() else None))
            session.add(cliente)
            session.commit()
            logger.info("Cliente creado: %s", cliente.id)
            return True, "Cliente creado exitosamente"
        except IntegrityError as ie:
            session.rollback()
            logger.warning("IntegrityError creando cliente: %s", ie)
            return False, "Email ya registrado"
        except Exception as e:
            session.rollback()
            logger.exception("Error creando cliente")
            return False, f"Error: {str(e)}"
        finally:
            session.close()

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Validación sencilla de email (no exhaustiva)."""
        if not email or not isinstance(email, str):
            return False
        # RFC-complete validation is complex; usar una comprobación razonable
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return re.match(pattern, email.strip()) is not None

    @staticmethod
    def _is_valid_telefono(telefono: Optional[str]) -> bool:
        """Valida teléfono: permite dígitos, espacios, +, -, paréntesis; longitud razonable."""
        if telefono is None:
            return True
        if not isinstance(telefono, str):
            return False
        t = telefono.strip()
        if t == "":
            return True
        pattern = r"^[0-9+\-\s()]{7,20}$"
        return re.match(pattern, t) is not None
    
    @staticmethod
    def listar():
        """Lista todos los clientes."""
        session = get_session()
        try:
            clientes = session.query(Cliente).all()
            # Forzar la carga de datos antes de cerrar
            for cliente in clientes:
                _ = cliente.compras_totales
            return clientes
        except Exception:
            logger.exception("Error listando clientes")
            return []
        finally:
            session.close()
    
    @staticmethod
    def buscar(cliente_id):
        """Busca un cliente por ID."""
        session = get_session()
        try:
            return session.query(Cliente).filter_by(id=cliente_id).first()
        except Exception:
            logger.exception("Error buscando cliente %s", cliente_id)
            return None
        finally:
            session.close()
    
    @staticmethod
    def actualizar(cliente_id, **kwargs) -> Tuple[bool, str]:
        """Actualiza un cliente. Retorna (ok, mensaje)."""
        session = get_session()
        try:
            cliente = session.query(Cliente).filter_by(id=cliente_id).first()
            if not cliente:
                return False, "Cliente no encontrado"

            # Validaciones específicas
            if 'nombre' in kwargs:
                nombre_val = kwargs['nombre']
                if not nombre_val or not str(nombre_val).strip():
                    return False, "Nombre inválido"
                kwargs['nombre'] = str(nombre_val).strip()

            if 'email' in kwargs:
                email_val = kwargs['email']
                if not isinstance(email_val, str):
                    return False, "Email inválido"
                email_norm = email_val.strip().lower()
                if not ClienteManager._is_valid_email(email_norm):
                    return False, "Email inválido"
                # Comprobar duplicado (otro cliente con mismo email)
                existente = session.query(Cliente).filter(Cliente.email == email_norm, Cliente.id != cliente_id).first()
                if existente:
                    return False, "Email ya registrado por otro cliente"
                kwargs['email'] = email_norm

            if 'telefono' in kwargs:
                telefono_val = kwargs['telefono']
                if not ClienteManager._is_valid_telefono(telefono_val):
                    return False, "Teléfono inválido"
                if telefono_val and isinstance(telefono_val, str) and len(telefono_val.strip()) > 20:
                    return False, "Teléfono demasiado largo (máx. 20 caracteres)"
                kwargs['telefono'] = telefono_val if telefono_val is None else telefono_val.strip()

            for key, value in kwargs.items():
                if hasattr(cliente, key):
                    setattr(cliente, key, value)

            try:
                session.commit()
            except IntegrityError as ie:
                session.rollback()
                logger.warning("IntegrityError actualizando cliente %s: %s", cliente_id, ie)
                return False, "Error de integridad al actualizar cliente"

            logger.info("Cliente actualizado: %s", cliente_id)
            return True, "Cliente actualizado"
        except Exception as e:
            session.rollback()
            logger.exception("Error actualizando cliente %s", cliente_id)
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def eliminar(cliente_id) -> Tuple[bool, str]:
        """Elimina un cliente."""
        session = get_session()
        try:
            cliente = session.query(Cliente).filter_by(id=cliente_id).first()
            if not cliente:
                return False, "Cliente no encontrado"

            session.delete(cliente)
            session.commit()
            logger.info("Cliente eliminado: %s", cliente_id)
            return True, "Cliente eliminado"
        except Exception as e:
            session.rollback()
            logger.exception("Error eliminando cliente %s", cliente_id)
            return False, f"Error: {str(e)}"
        finally:
            session.close()
    
    @staticmethod
    def incrementar_compras(cliente_id) -> None:
        """Incrementa el contador de compras del cliente de forma segura."""
        session = get_session()
        try:
            cliente = session.query(Cliente).filter_by(id=cliente_id).first()
            if cliente:
                cliente.compras_totales = (cliente.compras_totales or 0) + 1
                session.commit()
                logger.debug("Incrementado contador de compras para %s", cliente_id)
        except Exception:
            session.rollback()
            logger.exception("Error incrementando compras para %s", cliente_id)
        finally:
            session.close()