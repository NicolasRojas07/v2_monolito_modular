"""
COMMON - Componentes compartidos entre módulos
==============================================
Este módulo contiene las utilidades y abstracciones comunes
que son usadas por todos los módulos del sistema.
"""

from datetime import datetime
from typing import Protocol, List, Dict, Any, Optional
from abc import ABC, abstractmethod
import uuid


def generar_id() -> str:
    return str(uuid.uuid4())


def formatear_fecha(fecha: datetime) -> str:
    return fecha.strftime("%Y-%m-%d %H:%M:%S")


class ValidationError(Exception):
    pass


class NotFoundError(Exception):
    pass


# ============================================================================
# CONTRATOS / INTERFACES (Puertos)
# ============================================================================

class UsuarioRepositoryInterface(Protocol):
    def guardar(self, usuario: Dict) -> Dict: ...
    def obtener_por_id(self, usuario_id: str) -> Optional[Dict]: ...
    def listar_todos(self) -> List[Dict]: ...
    def actualizar(self, usuario_id: str, datos: Dict) -> Optional[Dict]: ...
    def existe_email(self, email: str, exclude_id: Optional[str] = None) -> bool: ...


class PedidoRepositoryInterface(Protocol):
    def guardar(self, pedido: Dict) -> Dict: ...
    def obtener_por_id(self, pedido_id: str) -> Optional[Dict]: ...
    def listar_por_usuario(self, usuario_id: str) -> List[Dict]: ...
    def listar_todos(self) -> List[Dict]: ...
    def actualizar(self, pedido_id: str, datos: Dict) -> Optional[Dict]: ...


class PagoRepositoryInterface(Protocol):
    def guardar(self, pago: Dict) -> Dict: ...
    def obtener_por_id(self, pago_id: str) -> Optional[Dict]: ...
    def listar_todos(self) -> List[Dict]: ...
    def actualizar(self, pago_id: str, datos: Dict) -> Optional[Dict]: ...


class PaymentGatewayInterface(Protocol):
    def procesar_pago(self, monto: float, metodo: str, referencia: str) -> Dict: ...
    def reembolsar(self, transaccion_id: str) -> Dict: ...


# ============================================================================
# IMPLEMENTACIONES IN-MEMORY DE LOS REPOSITORIOS
# ============================================================================

class InMemoryUsuarioRepository:
    def __init__(self):
        self._db: Dict[str, Any] = {}

    def save(self, usuario):
        uid = usuario.get("id") if isinstance(usuario, dict) else getattr(usuario, "id", None)
        if not uid:
            raise ValueError("Usuario sin id")
        self._db[uid] = usuario
        return usuario

    # Alias (contratos antiguos en español)
    def guardar(self, usuario):
        return self.save(usuario)

    def find_by_id(self, usuario_id: str):
        return self._db.get(usuario_id)

    def obtener_por_id(self, usuario_id: str):
        return self.find_by_id(usuario_id)

    def find_all(self) -> List[Any]:
        return list(self._db.values())

    def listar_todos(self) -> List[Any]:
        return self.find_all()

    def update(self, usuario_id: str, datos: Dict):
        usuario = self._db.get(usuario_id)
        if not usuario:
            return None
        if isinstance(usuario, dict):
            usuario.update(datos)
            return usuario
        for k, v in datos.items():
            setattr(usuario, k, v)
        return usuario

    def actualizar(self, usuario_id: str, datos: Dict):
        return self.update(usuario_id, datos)

    def email_exists(self, email: str, exclude_id: Optional[str] = None) -> bool:
        for u in self._db.values():
            u_email = u.get("email") if isinstance(u, dict) else getattr(u, "email", None)
            u_id = u.get("id") if isinstance(u, dict) else getattr(u, "id", None)
            if u_email == email and u_id != exclude_id:
                return True
        return False

    def existe_email(self, email: str, exclude_id: Optional[str] = None) -> bool:
        return self.email_exists(email, exclude_id)


class InMemoryPedidoRepository:
    def __init__(self):
        self._db: Dict[str, Any] = {}

    def save(self, pedido):
        pid = pedido.get("id") if isinstance(pedido, dict) else getattr(pedido, "id", None)
        if not pid:
            raise ValueError("Pedido sin id")
        self._db[pid] = pedido
        return pedido

    def guardar(self, pedido):
        return self.save(pedido)

    def find_by_id(self, pedido_id: str):
        return self._db.get(pedido_id)

    def obtener_por_id(self, pedido_id: str):
        return self.find_by_id(pedido_id)

    def find_by_usuario(self, usuario_id: str) -> List[Any]:
        out: List[Any] = []
        for p in self._db.values():
            p_uid = p.get("usuario_id") if isinstance(p, dict) else getattr(p, "usuario_id", None)
            if p_uid == usuario_id:
                out.append(p)
        return out

    def listar_por_usuario(self, usuario_id: str) -> List[Any]:
        return self.find_by_usuario(usuario_id)

    def find_all(self) -> List[Any]:
        return list(self._db.values())

    def listar_todos(self) -> List[Any]:
        return self.find_all()

    def update(self, pedido_id: str, datos: Dict):
        pedido = self._db.get(pedido_id)
        if not pedido:
            return None
        if isinstance(pedido, dict):
            pedido.update(datos)
            return pedido
        for k, v in datos.items():
            setattr(pedido, k, v)
        return pedido

    def actualizar(self, pedido_id: str, datos: Dict):
        return self.update(pedido_id, datos)


class InMemoryPagoRepository:
    def __init__(self):
        self._db: Dict[str, Any] = {}

    def save(self, pago):
        pid = pago.get("id") if isinstance(pago, dict) else getattr(pago, "id", None)
        if not pid:
            raise ValueError("Pago sin id")
        self._db[pid] = pago
        return pago

    def guardar(self, pago):
        return self.save(pago)

    def find_by_id(self, pago_id: str):
        return self._db.get(pago_id)

    def obtener_por_id(self, pago_id: str):
        return self.find_by_id(pago_id)

    def find_all(self) -> List[Any]:
        return list(self._db.values())

    def listar_todos(self) -> List[Any]:
        return self.find_all()

    def update(self, pago_id: str, datos: Dict):
        pago = self._db.get(pago_id)
        if not pago:
            return None
        if isinstance(pago, dict):
            pago.update(datos)
            return pago
        for k, v in datos.items():
            setattr(pago, k, v)
        return pago

    def actualizar(self, pago_id: str, datos: Dict):
        return self.update(pago_id, datos)


class SimulatedPaymentGateway:
    def procesar_pago(self, monto: float, metodo: str, referencia: str) -> Dict:
        return {
            "id": generar_id(),
            "monto": monto,
            "metodo": metodo,
            "referencia": referencia,
            "estado": "completado",
            "fecha": datetime.now()
        }
    
    def reembolsar(self, transaccion_id: str) -> Dict:
        return {
            "transaccion_id": transaccion_id,
            "estado": "reembolsado",
            "fecha_reembolso": datetime.now()
        }
