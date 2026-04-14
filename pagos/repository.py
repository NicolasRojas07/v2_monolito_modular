"""
CAPA DE REPOSITORIO - Persistencia de datos de pagos
"""

from typing import Optional, List
from .model import Pago


class PagoRepository:
    """
    Interfaz de repositorio para pagos.
    Define el contrato que debe cumplir cualquier implementación.
    """
    
    def guardar(self, pago: Pago) -> Pago:
        raise NotImplementedError
    
    def obtener_por_id(self, pago_id: str) -> Optional[Pago]:
        raise NotImplementedError
    
    def listar_todos(self) -> List[Pago]:
        raise NotImplementedError
    
    def listar_por_pedido(self, pedido_id: str) -> List[Pago]:
        raise NotImplementedError
    
    def actualizar(self, pago_id: str, pago: Pago) -> Optional[Pago]:
        raise NotImplementedError
