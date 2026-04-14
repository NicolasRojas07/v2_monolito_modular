"""
CAPA DE SERVICIO - Lógica de negocio del módulo pagos
"""

from typing import List, Optional, Protocol
from datetime import datetime

from common import generar_id, ValidationError, NotFoundError
from .model import Pago, PagoCreate, PagoEstado, MetodoPago


class PagoRepositoryInterface(Protocol):
    def save(self, pago: Pago) -> Pago: ...
    def find_by_id(self, pago_id: str) -> Optional[Pago]: ...
    def find_all(self) -> List[Pago]: ...
    def update(self, pago_id: str, datos: dict) -> Optional[Pago]: ...


class PaymentGatewayInterface(Protocol):
    def procesar_pago(self, monto: float, metodo: str, referencia: str) -> dict: ...
    def reembolsar(self, transaccion_id: str) -> dict: ...


class PagoRepository:
    def __init__(self, storage=None):
        self._storage = storage or {}
    
    def save(self, pago: Pago) -> Pago:
        self._storage[pago.id] = pago
        return pago
    
    def find_by_id(self, pago_id: str) -> Optional[Pago]:
        return self._storage.get(pago_id)
    
    def find_all(self) -> List[Pago]:
        return list(self._storage.values())
    
    def update(self, pago_id: str, datos: dict) -> Optional[Pago]:
        pago = self._storage.get(pago_id)
        if pago:
            pago.__dict__.update(datos)
        return pago


class PagoService:
    def __init__(
        self, 
        repository: PagoRepository,
        payment_gateway: Optional[PaymentGatewayInterface] = None
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
    
    def crear_pago(self, datos: PagoCreate) -> Pago:
        errores = datos.validar()
        if errores:
            raise ValidationError(", ".join(errores))
        
        pago = Pago(
            id=generar_id(),
            monto=datos.monto,
            metodo=MetodoPago(datos.metodo),
            pedido_id=datos.pedido_id,
            fecha_creacion=datetime.now()
        )
        
        return self._repository.save(pago)
    
    def obtener_pago(self, pago_id: str) -> Pago:
        pago = self._repository.find_by_id(pago_id)
        if not pago:
            raise NotFoundError(f"Pago {pago_id} no encontrado")
        return pago
    
    def procesar_pago(self, pago_id: str, metodo: str = "tarjeta") -> Pago:
        pago = self._repository.find_by_id(pago_id)
        if not pago:
            raise NotFoundError(f"Pago {pago_id} no encontrado")
        
        if pago.estado == PagoEstado.REEMBOLSADO:
            raise ValidationError("El pago ya fue reembolsado")
        
        if pago.estado == PagoEstado.COMPLETADO:
            raise ValidationError("El pago ya fue procesado")
        
        try:
            metodo_pago = MetodoPago(metodo)
        except ValueError:
            raise ValidationError(f"Método de pago inválido: {metodo}")
        
        if self._payment_gateway:
            resultado = self._payment_gateway.procesar_pago(
                monto=pago.monto,
                metodo=metodo,
                referencia=pago.id
            )
            pago.referencia_externa = resultado.get("id")
        
        pago.metodo = metodo_pago
        pago.completar()
        self._repository.save(pago)
        
        return pago
    
    def reembolsar_pago(self, pago_id: str) -> Pago:
        pago = self._repository.find_by_id(pago_id)
        if not pago:
            raise NotFoundError(f"Pago {pago_id} no encontrado")
        
        if pago.estado != PagoEstado.COMPLETADO:
            raise ValidationError("Solo se pueden reembolsar pagos completados")
        
        if self._payment_gateway and pago.referencia_externa:
            self._payment_gateway.reembolsar(pago.referencia_externa)
        
        pago.reembolsar()
        self._repository.save(pago)
        
        return pago
    
    def listar_pagos(self) -> List[Pago]:
        return self._repository.find_all()
