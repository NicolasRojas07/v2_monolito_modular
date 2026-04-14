"""
CAPA DE MODELO - Definiciones de datos del módulo pagos
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class PagoEstado(Enum):
    PENDIENTE = "pendiente"
    COMPLETADO = "completado"
    FALLIDO = "fallido"
    REEMBOLSADO = "reembolsado"


class MetodoPago(Enum):
    TARJETA = "tarjeta"
    EFECTIVO = "efectivo"
    TRANSFERENCIA = "transferencia"


@dataclass
class Pago:
    id: str
    monto: float
    estado: PagoEstado = PagoEstado.PENDIENTE
    metodo: MetodoPago = MetodoPago.TARJETA
    pedido_id: Optional[str] = None
    fecha_creacion: datetime = field(default_factory=datetime.now)
    fecha_procesamiento: Optional[datetime] = None
    referencia_externa: Optional[str] = None
    
    def completar(self) -> None:
        self.estado = PagoEstado.COMPLETADO
        self.fecha_procesamiento = datetime.now()
    
    def reembolsar(self) -> None:
        if self.estado != PagoEstado.COMPLETADO:
            raise ValueError("Solo se pueden reembolsar pagos completados")
        self.estado = PagoEstado.REEMBOLSADO
        self.fecha_procesamiento = datetime.now()
    
    def fallar(self) -> None:
        self.estado = PagoEstado.FALLIDO
        self.fecha_procesamiento = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "monto": self.monto,
            "estado": self.estado.value,
            "metodo": self.metodo.value,
            "pedido_id": self.pedido_id,
            "fecha_creacion": self.fecha_creacion,
            "fecha_procesamiento": self.fecha_procesamiento,
            "referencia_externa": self.referencia_externa
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Pago":
        estado = data.get("estado", "pendiente")
        if isinstance(estado, str):
            estado = PagoEstado(estado)
        
        metodo = data.get("metodo", "tarjeta")
        if isinstance(metodo, str):
            metodo = MetodoPago(metodo)
        
        return cls(
            id=data["id"],
            monto=data["monto"],
            estado=estado,
            metodo=metodo,
            pedido_id=data.get("pedido_id"),
            fecha_creacion=data.get("fecha_creacion", datetime.now()),
            fecha_procesamiento=data.get("fecha_procesamiento"),
            referencia_externa=data.get("referencia_externa")
        )


@dataclass
class PagoCreate:
    monto: float
    metodo: str = "tarjeta"
    pedido_id: Optional[str] = None
    
    def validar(self) -> list:
        errores = []
        if self.monto <= 0:
            errores.append("El monto debe ser mayor a 0")
        try:
            MetodoPago(self.metodo)
        except ValueError:
            errores.append(f"Método de pago inválido: {self.metodo}")
        return errores
