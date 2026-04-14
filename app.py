"""
MONOLITO MODULAR - Sistema de Gestión (Versión 2)
=================================================
Este sistema está estructurado en módulos independientes con
separación clara de responsabilidades y bajo acoplamiento.
"""

from common import (
    InMemoryUsuarioRepository,
    InMemoryPedidoRepository,
    InMemoryPagoRepository,
    SimulatedPaymentGateway
)

from users import UsuarioService, UsuarioController
from users.model import UsuarioCreate, UsuarioUpdate

from orders import PedidoService, PedidoController

from payments import PagoService, PagoController


class AppFacade:
    """
    Fachada que coordina todos los módulos del sistema.
    Implementa el patrón de inyección de dependencias.
    """
    
    def __init__(self):
        self._inicializar_repositorios()
        self._inicializar_servicios()
        self._inicializar_controladores()
        self._configurar_dependencias_cruzadas()
    
    def _inicializar_repositorios(self):
        self.usuario_repo = InMemoryUsuarioRepository()
        self.pedido_repo = InMemoryPedidoRepository()
        self.pago_repo = InMemoryPagoRepository()
    
    def _inicializar_servicios(self):
        self.usuario_service = UsuarioService(self.usuario_repo)
        self.pago_service = PagoService(
            repository=self.pago_repo,
            payment_gateway=SimulatedPaymentGateway()
        )
        self.pedido_service = PedidoService(
            repository=self.pedido_repo,
            usuario_finder=UsuarioFinderAdapter(self.usuario_service),
            pago_creator=PagoCreatorAdapter(self.pago_service),
            pago_finder=PagoFinderAdapter(self.pago_service)
        )
    
    def _inicializar_controladores(self):
        self.usuario_ctrl = UsuarioController(self.usuario_service)
        self.pedido_ctrl = PedidoController(self.pedido_service)
        self.pago_ctrl = PagoController(self.pago_service)
    
    def _configurar_dependencias_cruzadas(self):
        pass


class UsuarioFinderAdapter:
    """Adapter para conectar el servicio de pedidos con usuarios"""
    def __init__(self, usuario_service):
        self._service = usuario_service
    
    def existe_usuario(self, usuario_id: str) -> bool:
        try:
            self._service.obtener_usuario(usuario_id)
            return True
        except:
            return False


class PagoCreatorAdapter:
    """Adapter para conectar el servicio de pedidos con pagos"""
    def __init__(self, pago_service):
        self._service = pago_service
    
    def crear_pago(self, monto: float, pedido_id: str, metodo: str) -> dict:
        pago = self._service.crear_pago(
            PagoCreate(monto=monto, pedido_id=pedido_id, metodo=metodo)
        )
        if isinstance(pago, dict):
            return pago
        return pago.to_dict()
    
    def procesar_pago(self, pago_id: str, metodo: str) -> dict:
        pago = self._service.procesar_pago(pago_id, metodo)
        if isinstance(pago, dict):
            return pago
        return pago.to_dict()
    
    def reembolsar_pago(self, pago_id: str) -> dict:
        return self._service.reembolsar_pago(pago_id).to_dict()


class PagoFinderAdapter:
    """Adapter para consultar pagos desde pedidos"""
    def __init__(self, pago_service):
        self._service = pago_service
    
    def obtener_pago(self, pago_id: str) -> dict:
        return self._service.obtener_pago(pago_id).to_dict()
    
    def actualizar_estado_pago(self, pago_id: str, estado: str) -> None:
        pass


from payments.model import PagoCreate


def inicializar_datos_prueba(app: AppFacade):
    """Inicializa datos de prueba"""
    u1 = app.usuario_ctrl.crear_usuario("Juan Pérez", "juan@email.com", "123456789")
    u2 = app.usuario_ctrl.crear_usuario("María García", "maria@email.com", "987654321")
    
    p1 = app.pedido_ctrl.crear_pedido(
        usuario_id=u1["id"],
        productos=[{"nombre": "Laptop", "precio": 1500, "cantidad": 1}],
        direccion_envio="Calle Principal 123"
    )
    
    p2 = app.pedido_ctrl.crear_pedido(
        usuario_id=u2["id"],
        productos=[
            {"nombre": "Mouse", "precio": 50, "cantidad": 2},
            {"nombre": "Teclado", "precio": 100, "cantidad": 1}
        ],
        direccion_envio="Avenida Central 456"
    )
    
    return u1, u2


def menu_principal():
    app = AppFacade()
    inicializar_datos_prueba(app)
    
    while True:
        print("\n" + "=" * 50)
        print("SISTEMA DE GESTIÓN - MONOLITO MODULAR")
        print("=" * 50)
        print("1. Gestionar Usuarios")
        print("2. Gestionar Pedidos")
        print("3. Gestionar Pagos")
        print("4. Reportes")
        print("5. Salir")
        
        opcion = input("\nSeleccione una opción: ")
        
        if opcion == "1":
            menu_usuarios(app)
        elif opcion == "2":
            menu_pedidos(app)
        elif opcion == "3":
            menu_pagos(app)
        elif opcion == "4":
            menu_reportes(app)
        elif opcion == "5":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida")


def menu_usuarios(app: AppFacade):
    while True:
        print("\n--- Gestión de Usuarios ---")
        print("1. Crear usuario")
        print("2. Listar usuarios")
        print("3. Ver usuario")
        print("4. Actualizar usuario")
        print("5. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            nombre = input("Nombre: ")
            email = input("Email: ")
            telefono = input("Teléfono (opcional): ")
            try:
                usuario = app.usuario_ctrl.crear_usuario(nombre, email, telefono)
                print(f"[OK] Usuario creado: {usuario['id']}")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            usuarios = app.usuario_ctrl.listar_usuarios()
            if usuarios:
                for u in usuarios:
                    print(f"- ID: {u['id']}")
                    print(f"  Nombre: {u['nombre']}")
                    print(f"  Email: {u['email']}")
                    print(f"  Pedidos: {len(u['pedido_ids'])}")
                    print()
            else:
                print("No hay usuarios registrados")
        
        elif opcion == "3":
            usuario_id = input("ID del usuario: ")
            usuario = app.usuario_ctrl.obtener_usuario(usuario_id)
            if usuario:
                print(f"Nombre: {usuario['nombre']}")
                print(f"Email: {usuario['email']}")
                print(f"Pedidos: {len(usuario['pedido_ids'])}")
            else:
                print("Usuario no encontrado")
        
        elif opcion == "4":
            usuario_id = input("ID del usuario: ")
            nombre = input("Nuevo nombre (Enter para omitir): ")
            email = input("Nuevo email (Enter para omitir): ")
            kwargs = {}
            if nombre:
                kwargs["nombre"] = nombre
            if email:
                kwargs["email"] = email
            try:
                app.usuario_ctrl.actualizar_usuario(usuario_id, **kwargs)
                print("[OK] Usuario actualizado")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "5":
            break


def menu_pedidos(app: AppFacade):
    while True:
        print("\n--- Gestión de Pedidos ---")
        print("1. Crear pedido")
        print("2. Listar pedidos")
        print("3. Ver pedido")
        print("4. Cancelar pedido")
        print("5. Confirmar pedido (pagar)")
        print("6. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            usuario_id = input("ID del usuario: ")
            direccion = input("Dirección de envío: ")
            print("Productos (separados por coma, formato: nombre:precio:cantidad)")
            productos_input = input("Productos: ")
            
            productos = []
            for prod in productos_input.split(","):
                parts = prod.strip().split(":")
                if len(parts) >= 2:
                    productos.append({
                        "nombre": parts[0],
                        "precio": float(parts[1]),
                        "cantidad": int(parts[2]) if len(parts) > 2 else 1
                    })
            
            try:
                pedido = app.pedido_ctrl.crear_pedido(usuario_id, productos, direccion)
                print(f"[OK] Pedido creado: {pedido['id']}")
                print(f"  Total: ${pedido['total']}")
                print(f"  Estado: {pedido['estado']}")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            usuario_id = input("Filtrar por usuario (Enter para todos): ")
            pedidos = app.pedido_ctrl.listar_pedidos(usuario_id if usuario_id else None)
            for p in pedidos:
                print(f"- Pedido {p['id'][:8]}... | Total: ${p['total']} | Estado: {p['estado']}")
        
        elif opcion == "3":
            pedido_id = input("ID del pedido: ")
            pedido = app.pedido_ctrl.obtener_pedido(pedido_id)
            if pedido:
                print(f"Usuario: {pedido['usuario_id']}")
                print(f"Total: ${pedido['total']}")
                print(f"Estado: {pedido['estado']}")
                print(f"Productos: {pedido['productos']}")
            else:
                print("Pedido no encontrado")
        
        elif opcion == "4":
            pedido_id = input("ID del pedido: ")
            try:
                app.pedido_ctrl.cancelar_pedido(pedido_id)
                print("[OK] Pedido cancelado")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "5":
            pedido_id = input("ID del pedido: ")
            metodo = input("Método (tarjeta/efectivo/transferencia): ")
            try:
                app.pedido_ctrl.confirmar_pedido(pedido_id, metodo)
                print("[OK] Pedido confirmado y pagado")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "6":
            break


def menu_pagos(app: AppFacade):
    while True:
        print("\n--- Gestión de Pagos ---")
        print("1. Crear pago")
        print("2. Ver pago")
        print("3. Procesar pago")
        print("4. Reembolsar pago")
        print("5. Volver")
        
        opcion = input("Seleccione: ")
        
        if opcion == "1":
            monto = float(input("Monto: "))
            metodo = input("Método (tarjeta/efectivo/transferencia): ")
            try:
                pago = app.pago_ctrl.crear_pago(monto=monto, metodo=metodo)
                print(f"[OK] Pago creado: {pago['id']}")
                print(f"  Estado: {pago['estado']}")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "2":
            pago_id = input("ID del pago: ")
            pago = app.pago_ctrl.obtener_pago(pago_id)
            if pago:
                print(f"Monto: ${pago['monto']}")
                print(f"Estado: {pago['estado']}")
                print(f"Método: {pago['metodo']}")
            else:
                print("Pago no encontrado")
        
        elif opcion == "3":
            pago_id = input("ID del pago: ")
            metodo = input("Método (tarjeta/efectivo/transferencia): ")
            try:
                app.pago_ctrl.procesar_pago(pago_id, metodo)
                print("[OK] Pago procesado")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "4":
            pago_id = input("ID del pago: ")
            try:
                app.pago_ctrl.reembolsar_pago(pago_id)
                print("[OK] Pago reembolsado")
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        
        elif opcion == "5":
            break


def menu_reportes(app: AppFacade):
    print("\n--- Reportes ---")
    # Mantener consistencia con v1 (resumen general sin filtros):
    # - ventas: suma de totales de pedidos
    # - pedidos: cantidad de pedidos
    # - pagos completados: cantidad de pagos creados (en v1 se crean como completados)
    pagos = app.pago_ctrl.listar_pagos()
    pedidos = app.pedido_ctrl.listar_pedidos()

    total_ventas = sum(p["total"] for p in pedidos)
    completados = len(pagos)
    reembolsados = len([p for p in pagos if p.get("estado") == "reembolsado"])
    
    print(f"\nTotal Ventas: ${total_ventas}")
    print(f"Total Pedidos: {len(pedidos)}")
    print(f"Pagos Completados: {completados}")
    print(f"Pagos Reembolsados: {reembolsados}")


if __name__ == "__main__":
    print("=" * 50)
    print("MONOLITO MODULAR - Sistema de Gestión")
    print("=" * 50)
    print("\n[OK] Arquitectura modular con bajo acoplamiento")
    print("  Módulos: usuarios, pedidos, pagos")
    print("  Cada módulo tiene su propia estructura en capas")
    
    menu_principal()
