"""
CAPA DE CONTROLADOR - Interfaz de entrada del módulo usuarios
"""

from typing import List, Optional
from .model import UsuarioCreate, UsuarioUpdate
from .service import UsuarioService
from common import ValidationError, NotFoundError


class UsuarioController:
    def __init__(self, service: UsuarioService):
        self._service = service
    
    def crear_usuario(self, nombre: str, email: str, telefono: str = "") -> dict:
        datos = UsuarioCreate(nombre=nombre, email=email, telefono=telefono)
        usuario = self._service.crear_usuario(datos)
        # El usuario puede ser un objeto o un diccionario
        if isinstance(usuario, dict):
            return usuario
        return usuario.to_dict()
    
    def obtener_usuario(self, usuario_id: str) -> Optional[dict]:
        try:
            usuario = self._service.obtener_usuario(usuario_id)
            if isinstance(usuario, dict):
                return usuario
            return usuario.to_dict()
        except NotFoundError:
            return None
    
    def listar_usuarios(self) -> List[dict]:
        usuarios = self._service.listar_usuarios()
        return [u if isinstance(u, dict) else u.to_dict() for u in usuarios]
    
    def actualizar_usuario(self, usuario_id: str, **kwargs) -> Optional[dict]:
        datos = UsuarioUpdate(
            nombre=kwargs.get("nombre"),
            email=kwargs.get("email"),
            telefono=kwargs.get("telefono")
        )
        try:
            usuario = self._service.actualizar_usuario(usuario_id, datos)
            return usuario if isinstance(usuario, dict) else usuario.to_dict()
        except NotFoundError:
            return None
