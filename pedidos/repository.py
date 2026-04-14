"""
CAPA DE REPOSITORIO - Persistencia de datos de pedidos
"""

from typing import Optional, List
from .model import Pedido


class PedidoRepository:
    """
    Interfaz de repositorio para pedidos.
    Define el contrato que debe cumplir cualquier implementación.
    """
    
    def guardar(self, pedido: Pedido) -> Pedido:
        raise NotImplementedError
    
    def obtener_por_id(self, pedido_id: str) -> Optional[Pedido]:
        raise NotImplementedError
    
    def listar_todos(self) -> List[Pedido]:
        raise NotImplementedError
    
    def listar_por_usuario(self, usuario_id: str) -> List[Pedido]:
        raise NotImplementedError
    
    def actualizar(self, pedido_id: str, pedido: Pedido) -> Optional[Pedido]:
        raise NotImplementedError
