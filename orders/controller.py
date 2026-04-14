"""
CAPA DE CONTROLADOR - Interfaz de entrada del módulo pedidos
"""

from typing import List, Optional
from .model import PedidoCreate
from .service import PedidoService
from common import ValidationError, NotFoundError


class PedidoController:
    def __init__(self, service: PedidoService):
        self._service = service
    
    def crear_pedido(
        self, 
        usuario_id: str, 
        productos: List[dict], 
        direccion_envio: str
    ) -> dict:
        datos = PedidoCreate(
            usuario_id=usuario_id,
            productos=productos,
            direccion_envio=direccion_envio
        )
        try:
            pedido = self._service.crear_pedido(datos)
            if isinstance(pedido, dict):
                return pedido
            return pedido.to_dict()
        except (ValidationError, NotFoundError) as e:
            raise ValidationError(str(e))
    
    def obtener_pedido(self, pedido_id: str) -> Optional[dict]:
        try:
            pedido = self._service.obtener_pedido(pedido_id)
            if isinstance(pedido, dict):
                return pedido
            return pedido.to_dict()
        except NotFoundError:
            return None
    
    def listar_pedidos(self, usuario_id: Optional[str] = None) -> List[dict]:
        pedidos = self._service.listar_pedidos(usuario_id)
        return [p if isinstance(p, dict) else p.to_dict() for p in pedidos]
    
    def cancelar_pedido(self, pedido_id: str) -> Optional[dict]:
        try:
            pedido = self._service.cancelar_pedido(pedido_id)
            return pedido if isinstance(pedido, dict) else pedido.to_dict()
        except (NotFoundError, ValidationError):
            return None
    
    def confirmar_pedido(self, pedido_id: str, metodo_pago: str = "tarjeta") -> Optional[dict]:
        try:
            pedido = self._service.confirmar_pedido(pedido_id, metodo_pago)
            return pedido if isinstance(pedido, dict) else pedido.to_dict()
        except (NotFoundError, ValidationError):
            return None
    
    def enviar_pedido(self, pedido_id: str) -> Optional[dict]:
        try:
            pedido = self._service.enviar_pedido(pedido_id)
            return pedido if isinstance(pedido, dict) else pedido.to_dict()
        except (NotFoundError, ValidationError):
            return None
