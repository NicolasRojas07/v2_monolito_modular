"""
CAPA DE MODELO - Definiciones de datos del módulo usuarios
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Usuario:
    id: str
    nombre: str
    email: str
    telefono: str = ""
    fecha_registro: datetime = field(default_factory=datetime.now)
    pedido_ids: List[str] = field(default_factory=list)
    
    def agregar_pedido(self, pedido_id: str) -> None:
        if pedido_id not in self.pedido_ids:
            self.pedido_ids.append(pedido_id)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "email": self.email,
            "telefono": self.telefono,
            "fecha_registro": self.fecha_registro,
            "pedido_ids": self.pedido_ids
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Usuario":
        return cls(
            id=data["id"],
            nombre=data["nombre"],
            email=data["email"],
            telefono=data.get("telefono", ""),
            fecha_registro=data.get("fecha_registro", datetime.now()),
            pedido_ids=data.get("pedido_ids", [])
        )


@dataclass
class UsuarioCreate:
    nombre: str
    email: str
    telefono: str = ""
    
    def validar(self) -> List[str]:
        errores = []
        if not self.nombre:
            errores.append("El nombre es requerido")
        if not self.email:
            errores.append("El email es requerido")
        elif "@" not in self.email or "." not in self.email:
            errores.append("El email no es válido")
        return errores


@dataclass
class UsuarioUpdate:
    nombre: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    
    def validar(self, email_existe_fn=None, exclude_id: Optional[str] = None) -> List[str]:
        errores = []
        if self.email:
            if "@" not in self.email or "." not in self.email:
                errores.append("El email no es válido")
            elif email_existe_fn and email_existe_fn(self.email, exclude_id):
                errores.append("El email ya está registrado")
        return errores
