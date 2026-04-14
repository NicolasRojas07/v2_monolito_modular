"""
CAPA DE REPOSITORIO - Persistencia de datos de usuarios
"""

from typing import Optional, List
from .model import Usuario


class UsuarioRepository:
    """
    Interfaz de repositorio para usuarios.
    Define el contrato que debe cumplir cualquier implementación.
    """
    
    def guardar(self, usuario: Usuario) -> Usuario:
        raise NotImplementedError
    
    def obtener_por_id(self, usuario_id: str) -> Optional[Usuario]:
        raise NotImplementedError
    
    def listar_todos(self) -> List[Usuario]:
        raise NotImplementedError
    
    def actualizar(self, usuario_id: str, usuario: Usuario) -> Optional[Usuario]:
        raise NotImplementedError
    
    def existe_email(self, email: str, exclude_id: Optional[str] = None) -> bool:
        raise NotImplementedError
