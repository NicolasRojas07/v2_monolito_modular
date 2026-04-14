"""
CAPA DE SERVICIO - Lógica de negocio del módulo pedidos
"""

from typing import List, Optional, Protocol
from datetime import datetime

from common import generar_id, ValidationError, NotFoundError
from .model import Pedido, PedidoCreate, PedidoEstado, Producto


class UsuarioFinderInterface(Protocol):
    def existe_usuario(self, usuario_id: str) -> bool: ...


class PagoCreatorInterface(Protocol):
    def crear_pago(self, monto: float, pedido_id: str, metodo: str) -> dict: ...
    def procesar_pago(self, pago_id: str, metodo: str) -> dict: ...
    def reembolsar_pago(self, pago_id: str) -> dict: ...


class PagoFinderInterface(Protocol):
    def obtener_pago(self, pago_id: str) -> Optional[dict]: ...
    def actualizar_estado_pago(self, pago_id: str, estado: str) -> None: ...


class PedidoRepository:
    def __init__(self, storage=None):
        self._storage = storage or {}
    
    def save(self, pedido: Pedido) -> Pedido:
        self._storage[pedido.id] = pedido
        return pedido
    
    def find_by_id(self, pedido_id: str) -> Optional[Pedido]:
        return self._storage.get(pedido_id)
    
    def find_by_usuario(self, usuario_id: str) -> List[Pedido]:
        return [p for p in self._storage.values() if p.usuario_id == usuario_id]
    
    def find_all(self) -> List[Pedido]:
        return list(self._storage.values())
    
    def update(self, pedido_id: str, datos: dict) -> Optional[Pedido]:
        pedido = self._storage.get(pedido_id)
        if pedido:
            if "estado" in datos:
                datos["estado"] = PedidoEstado(datos["estado"]) if isinstance(datos["estado"], str) else datos["estado"]
            pedido.__dict__.update(datos)
        return pedido


class PedidoService:
    def __init__(
        self,
        repository: PedidoRepository,
        usuario_finder: Optional[UsuarioFinderInterface] = None,
        pago_creator: Optional[PagoCreatorInterface] = None,
        pago_finder: Optional[PagoFinderInterface] = None
    ):
        self._repository = repository
        self._usuario_finder = usuario_finder
        self._pago_creator = pago_creator
        self._pago_finder = pago_finder
    
    def crear_pedido(self, datos: PedidoCreate) -> Pedido:
        errores = datos.validar()
        if errores:
            raise ValidationError(", ".join(errores))
        
        if self._usuario_finder and not self._usuario_finder.existe_usuario(datos.usuario_id):
            raise ValidationError("Usuario no encontrado")
        
        productos = [Producto.from_dict(p) for p in datos.productos]
        total = sum(p.subtotal for p in productos)
        
        pedido = Pedido(
            id=generar_id(),
            usuario_id=datos.usuario_id,
            productos=productos,
            direccion_envio=datos.direccion_envio,
            total=total,
            fecha_creacion=datetime.now()
        )
        
        if self._pago_creator:
            pago = self._pago_creator.crear_pago(
                monto=total,
                pedido_id=pedido.id,
                metodo="tarjeta"
            )
            pedido.pago_id = pago["id"]

            # Mimic v1 behavior:
            # - total > 1000 => payment starts as pendiente and order becomes pendiente_pago
            # - total <= 1000 => payment is processed and order remains confirmado
            if total > 1000:
                pedido.estado = PedidoEstado.PENDIENTE_PAGO
            else:
                self._pago_creator.procesar_pago(pago["id"], "tarjeta")
                pedido.confirmar()
        
        return self._repository.save(pedido)
    
    def obtener_pedido(self, pedido_id: str) -> Pedido:
        pedido = self._repository.find_by_id(pedido_id)
        if not pedido:
            raise NotFoundError(f"Pedido {pedido_id} no encontrado")
        return pedido
    
    def listar_pedidos(self, usuario_id: Optional[str] = None) -> List[Pedido]:
        if usuario_id:
            return self._repository.find_by_usuario(usuario_id)
        return self._repository.find_all()
    
    def cancelar_pedido(self, pedido_id: str) -> Pedido:
        pedido = self._repository.find_by_id(pedido_id)
        if not pedido:
            raise NotFoundError(f"Pedido {pedido_id} no encontrado")
        
        try:
            pedido.cancelar()
        except ValueError as e:
            raise ValidationError(str(e))
        
        if pedido.pago_id and self._pago_creator:
            try:
                self._pago_creator.reembolsar_pago(pedido.pago_id)
            except Exception:
                pass
        
        return self._repository.save(pedido)
    
    def confirmar_pedido(self, pedido_id: str, metodo_pago: str = "tarjeta") -> Pedido:
        pedido = self._repository.find_by_id(pedido_id)
        if not pedido:
            raise NotFoundError(f"Pedido {pedido_id} no encontrado")
        
        if pedido.estado != PedidoEstado.PENDIENTE_PAGO:
            raise ValidationError("El pedido no está pendiente de pago")
        
        if not pedido.pago_id and self._pago_creator:
            pago = self._pago_creator.crear_pago(
                monto=pedido.total,
                pedido_id=pedido.id,
                metodo=metodo_pago
            )
            pedido.pago_id = pago["id"]
        
        if pedido.pago_id and self._pago_creator:
            self._pago_creator.procesar_pago(pedido.pago_id, metodo_pago)
        
        pedido.confirmar()
        return self._repository.save(pedido)
    
    def enviar_pedido(self, pedido_id: str) -> Pedido:
        pedido = self._repository.find_by_id(pedido_id)
        if not pedido:
            raise NotFoundError(f"Pedido {pedido_id} no encontrado")
        
        try:
            pedido.enviar()
        except ValueError as e:
            raise ValidationError(str(e))
        
        return self._repository.save(pedido)
