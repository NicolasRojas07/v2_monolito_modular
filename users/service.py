"""
CAPA DE SERVICIO - Lógica de negocio del módulo usuarios
"""

from typing import List, Optional
from datetime import datetime

from common import generar_id, ValidationError, NotFoundError
from .model import Usuario, UsuarioCreate, UsuarioUpdate


class UsuarioRepository:
    def __init__(self, storage=None):
        self._storage = storage or {}
    
    def save(self, usuario: Usuario) -> Usuario:
        self._storage[usuario.id] = usuario
        return usuario
    
    def find_by_id(self, usuario_id: str) -> Optional[Usuario]:
        return self._storage.get(usuario_id)
    
    def find_all(self) -> List[Usuario]:
        return list(self._storage.values())
    
    def email_exists(self, email: str, exclude_id: Optional[str] = None) -> bool:
        for u in self._storage.values():
            if u.email == email and u.id != exclude_id:
                return True
        return False
    
    def update(self, usuario_id: str, datos: dict) -> Optional[Usuario]:
        usuario = self._storage.get(usuario_id)
        if usuario:
            if "nombre" in datos:
                usuario.nombre = datos["nombre"]
            if "email" in datos:
                usuario.email = datos["email"]
            if "telefono" in datos:
                usuario.telefono = datos["telefono"]
        return usuario


class UsuarioService:
    def __init__(self, repository: UsuarioRepository):
        self._repository = repository
    
    def crear_usuario(self, datos: UsuarioCreate) -> Usuario:
        errores = datos.validar()
        if errores:
            raise ValidationError(", ".join(errores))
        
        if self._repository.email_exists(datos.email):
            raise ValidationError("El email ya está registrado")
        
        usuario = Usuario(
            id=generar_id(),
            nombre=datos.nombre,
            email=datos.email,
            telefono=datos.telefono,
            fecha_registro=datetime.now()
        )
        
        return self._repository.save(usuario)
    
    def obtener_usuario(self, usuario_id: str) -> Optional[Usuario]:
        usuario = self._repository.find_by_id(usuario_id)
        if not usuario:
            raise NotFoundError(f"Usuario {usuario_id} no encontrado")
        return usuario
    
    def listar_usuarios(self) -> List[Usuario]:
        return self._repository.find_all()
    
    def actualizar_usuario(self, usuario_id: str, datos: UsuarioUpdate) -> Usuario:
        usuario = self._repository.find_by_id(usuario_id)
        if not usuario:
            raise NotFoundError(f"Usuario {usuario_id} no encontrado")
        
        update_data = {}
        if datos.nombre:
            update_data["nombre"] = datos.nombre
        if datos.email:
            update_data["email"] = datos.email
            if self._repository.email_exists(datos.email, usuario_id):
                raise ValidationError("El email ya está registrado")
        if datos.telefono is not None:
            update_data["telefono"] = datos.telefono
        
        if update_data:
            self._repository.update(usuario_id, update_data)
        
        return self._repository.find_by_id(usuario_id)
    
    def agregar_pedido_a_usuario(self, usuario_id: str, pedido_id: str) -> None:
        usuario = self._repository.find_by_id(usuario_id)
        if not usuario:
            raise NotFoundError(f"Usuario {usuario_id} no encontrado")
        usuario.agregar_pedido(pedido_id)
