"""
CAPA DE MODELO - Definiciones de datos del módulo pedidos
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any


class PedidoEstado(Enum):
    PENDIENTE_PAGO = "pendiente_pago"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"


@dataclass
class Producto:
    nombre: str
    precio: float
    cantidad: int = 1
    
    @property
    def subtotal(self) -> float:
        return self.precio * self.cantidad
    
    def to_dict(self) -> dict:
        return {
            "nombre": self.nombre,
            "precio": self.precio,
            "cantidad": self.cantidad,
            "subtotal": self.subtotal
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Producto":
        return cls(
            nombre=data["nombre"],
            precio=data["precio"],
            cantidad=data.get("cantidad", 1)
        )


@dataclass
class Pedido:
    id: str
    usuario_id: str
    productos: List[Producto]
    direccion_envio: str
    total: float = 0.0
    estado: PedidoEstado = PedidoEstado.CONFIRMADO
    pago_id: Optional[str] = None
    fecha_creacion: datetime = field(default_factory=datetime.now)
    fecha_actualizacion: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if self.total == 0.0 and self.productos:
            self.total = sum(p.subtotal for p in self.productos)
    
    def agregar_pago(self, pago_id: str) -> None:
        self.pago_id = pago_id
    
    def confirmar(self) -> None:
        self.estado = PedidoEstado.CONFIRMADO
        self.fecha_actualizacion = datetime.now()
    
    def cancelar(self) -> None:
        if self.estado in [PedidoEstado.ENVIADO, PedidoEstado.ENTREGADO]:
            raise ValueError("No se puede cancelar un pedido enviado o entregado")
        self.estado = PedidoEstado.CANCELADO
        self.fecha_actualizacion = datetime.now()
    
    def enviar(self) -> None:
        if self.estado != PedidoEstado.CONFIRMADO:
            raise ValueError("Solo se pueden enviar pedidos confirmados")
        self.estado = PedidoEstado.ENVIADO
        self.fecha_actualizacion = datetime.now()
    
    def entregar(self) -> None:
        if self.estado != PedidoEstado.ENVIADO:
            raise ValueError("Solo se pueden entregar pedidos enviados")
        self.estado = PedidoEstado.ENTREGADO
        self.fecha_actualizacion = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "productos": [p.to_dict() if isinstance(p, Producto) else p for p in self.productos],
            "direccion_envio": self.direccion_envio,
            "total": self.total,
            "estado": self.estado.value,
            "pago_id": self.pago_id,
            "fecha_creacion": self.fecha_creacion,
            "fecha_actualizacion": self.fecha_actualizacion
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Pedido":
        estado = data.get("estado", "pendiente_pago")
        if isinstance(estado, str):
            estado = PedidoEstado(estado)
        
        productos_data = data.get("productos", [])
        productos = [p if isinstance(p, Producto) else Producto.from_dict(p) for p in productos_data]
        
        return cls(
            id=data["id"],
            usuario_id=data["usuario_id"],
            productos=productos,
            direccion_envio=data["direccion_envio"],
            total=data.get("total", sum(p.subtotal for p in productos)),
            estado=estado,
            pago_id=data.get("pago_id"),
            fecha_creacion=data.get("fecha_creacion", datetime.now()),
            fecha_actualizacion=data.get("fecha_actualizacion", datetime.now())
        )


@dataclass
class PedidoCreate:
    usuario_id: str
    productos: List[Dict[str, Any]]
    direccion_envio: str
    
    def validar(self) -> List[str]:
        errores = []
        if not self.usuario_id:
            errores.append("El usuario_id es requerido")
        if not self.productos:
            errores.append("Debe haber al menos un producto")
        else:
            for i, prod in enumerate(self.productos):
                if prod.get("precio", 0) <= 0:
                    errores.append(f"El precio del producto {i} debe ser mayor a 0")
        if not self.direccion_envio:
            errores.append("La dirección de envío es requerida")
        return errores
