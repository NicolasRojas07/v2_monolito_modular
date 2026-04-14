"""
CAPA DE CONTROLADOR - Interfaz de entrada del módulo pagos
"""

from typing import List, Optional
from .model import PagoCreate
from .service import PagoService
from common import ValidationError, NotFoundError


class PagoController:
    def __init__(self, service: PagoService):
        self._service = service
    
    def crear_pago(self, monto: float, pedido_id: Optional[str] = None, metodo: str = "tarjeta") -> dict:
        datos = PagoCreate(monto=monto, metodo=metodo, pedido_id=pedido_id)
        pago = self._service.crear_pago(datos)
        if isinstance(pago, dict):
            return pago
        return pago.to_dict()
    
    def obtener_pago(self, pago_id: str) -> Optional[dict]:
        try:
            pago = self._service.obtener_pago(pago_id)
            if isinstance(pago, dict):
                return pago
            return pago.to_dict()
        except NotFoundError:
            return None
    
    def procesar_pago(self, pago_id: str, metodo: str = "tarjeta") -> Optional[dict]:
        try:
            pago = self._service.procesar_pago(pago_id, metodo)
            if isinstance(pago, dict):
                return pago
            return pago.to_dict()
        except (NotFoundError, ValidationError):
            return None
    
    def reembolsar_pago(self, pago_id: str) -> Optional[dict]:
        try:
            pago = self._service.reembolsar_pago(pago_id)
            if isinstance(pago, dict):
                return pago
            return pago.to_dict()
        except (NotFoundError, ValidationError):
            return None
    
    def listar_pagos(self) -> List[dict]:
        pagos = self._service.listar_pagos()
        return [p.to_dict() if not isinstance(p, dict) else p for p in pagos]
