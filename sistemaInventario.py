from collections import deque
import datetime
import random
# --------------------------Sitema de Inventario Grupo 2 B1 --------------
# Estructuras de Datos: Lista Enlazada, Pila, Cola de Prioridad
class NodoPedido:
    """Representa un nodo en la ListaPedidos."""
    def __init__(self, pedido):
        self.pedido = pedido
        self.siguiente = None


class ListaPedidos:
    """Lista Enlazada para gestionar pedidos pendientes."""
    def __init__(self):
        self.cabeza = None

    def agregar(self, pedido):
        """Agrega un pedido al final de la lista."""
        nuevo = NodoPedido(pedido)
        if not self.cabeza:
            self.cabeza = nuevo
        else:
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            actual.siguiente = nuevo

    def listar(self):
        """Retorna una lista de todos los pedidos."""
        actual = self.cabeza
        pedidos = []
        while actual:
            pedidos.append(actual.pedido)
            actual = actual.siguiente
        return pedidos

    def sacar_primero(self):
        """Remueve y retorna el primer pedido (comportamiento de Cola)."""
        if not self.cabeza:
            return None
        pedido = self.cabeza.pedido
        self.cabeza = self.cabeza.siguiente
        return pedido

    def eliminar_por_cliente(self, cliente):
        """Elimina el primer pedido encontrado de un cliente específico."""
        actual = self.cabeza
        anterior = None
        while actual:
            if actual.pedido["cliente"]["nombre"].lower() == cliente.lower():
                if anterior:
                    anterior.siguiente = actual.siguiente
                else:
                    self.cabeza = actual.siguiente
                return True
            anterior = actual
            actual = actual.siguiente
        return False

    def modificar_pedido(self, pedido_id, nuevos_items):
        """Modifica los items de un pedido por su ID."""
        actual = self.cabeza
        while actual:
            if actual.pedido["id"] == pedido_id:
                # Se asume que la modificación convierte el pedido a items individuales
                actual.pedido["items"] = nuevos_items
                # Elimina campos de ramillete si existen
                actual.pedido.pop("producto", None)
                actual.pedido.pop("cantidad", None)
                return True
            actual = actual.siguiente
        return False


class PilaHistorial:
    """Implementa una Pila para el historial de acciones."""
    def __init__(self):
        self.items = []

    def push(self, accion):
        """Agrega una acción al historial."""
        self.items.append(accion)

    def listar(self):
        """Retorna la lista de acciones en orden LIFO (último en entrar, primero en salir)."""
        return list(reversed(self.items))


class ColaEnvios:
    """Implementa una Cola de prioridad (Internacional > Nacional) para envíos."""
    def __init__(self):
        self.internacional = deque()
        self.nacional = deque()

    def encolar(self, envio, destino="nacional"):
        """Agrega un envío a la cola correspondiente."""
        if destino.lower() == "internacional":
            self.internacional.append(envio)
        else:
            self.nacional.append(envio)

    def desencolar(self):
        """Saca el primer envío, priorizando internacional."""
        if self.internacional:
            return self.internacional.popleft()
        elif self.nacional:
            return self.nacional.popleft()
        else:
            return None

    def listar(self):
        """Retorna una lista de todos los envíos pendientes (Internacional primero)."""
        return list(self.internacional) + list(self.nacional)


class NodoMovimiento:
    """Representa un nodo en la ListaMovimientos."""
    def __init__(self, descripcion):
        self.descripcion = descripcion
        self.siguiente = None


class ListaMovimientos:
    """Lista Enlazada para movimientos de inventario (comportamiento de Pila)."""
    def __init__(self):
        self.cabeza = None

    def agregar(self, descripcion):
        """Agrega un movimiento al inicio de la lista (LIFO)."""
        nuevo = NodoMovimiento(descripcion)
        nuevo.siguiente = self.cabeza
        self.cabeza = nuevo

    def listar(self):
        """Retorna la lista de movimientos en orden LIFO."""
        actual = self.cabeza
        movimientos = []
        while actual:
            movimientos.append(actual.descripcion)
            actual = actual.siguiente
        return movimientos


# Sistema Principal


class SistemaPedidos:
    """Clase principal para la gestión de inventario y pedidos."""
    def __init__(self):
        self.inventario = {
            '0001': {'nombre': 'ROSA', 'color': 'ROJO', 'stock': 120, 'precio': 1.50, 'tipo': 'Flor'},
            '0002': {'nombre': 'ROSA', 'color': 'BLANCO', 'stock': 132, 'precio': 1.50, 'tipo': 'Flor'},
            '0003': {'nombre': 'ROSA', 'color': 'AMARILLO', 'stock': 118, 'precio': 1.50, 'tipo': 'Flor'},
            '0004': {'nombre': 'TULIPAN', 'color': 'MORADO', 'stock': 98, 'precio': 2.00, 'tipo': 'Flor'},
            '0005': {'nombre': 'GIRASOL', 'color': 'AMARILLO', 'stock': 75, 'precio': 2.50, 'tipo': 'Flor'},
            '0006': {'nombre': 'ORQUIDEA', 'color': 'BLANCO', 'stock': 55, 'precio': 5.00, 'tipo': 'Flor'},
            '0007': {'nombre': 'CLAVEL', 'color': 'ROJO', 'stock': 85, 'precio': 1.25, 'tipo': 'Flor'},
            '0008': {'nombre': 'LIRIOS', 'color': 'ROSA', 'stock': 68, 'precio': 3.00, 'tipo': 'Flor'},
        }
        self.pedidos = ListaPedidos()
        self.historial = PilaHistorial()
        self.envios = ColaEnvios()
        self.movimientos = ListaMovimientos()
        self.proximo_pedido_id = 1000  # No usado, pero mantenido por consistencia.

        # Mapeo de ramilletes a flores y cantidades
        self.ramilletes_composicion = {
            "Premium (24 flores)": {"ROSA": 12, "TULIPAN": 6, "LIRIOS": 6},
            "Clásico (18 flores)": {"ROSA": 9, "GIRASOL": 5, "CLAVEL": 4},
            "Pequeño (12 flores)": {"ROSA": 6, "ORQUIDEA": 3, "CLAVEL": 3},
            "Mini (6 flores)": {"ROSA": 6},
        }

    def mostrar_inventario(self):
        """Muestra el inventario completo con detalles."""
        print("\nINVENTARIO ACTUAL")
        print("ID      Nombre      Color       Stock      Precio")
        print("-------------------------------------------------")
        for codigo, datos in self.inventario.items():
            print(f"{codigo:<6}{datos['nombre']:<12}{datos['color']:<12}{datos['stock']:<9}${datos['precio']:.2f}")

    def mostrar_inventario_nombre(self):
        """Muestra solo el nombre de los productos disponibles."""
        print("\nINVENTARIO ACTUAL DISPONIBLE (Nombre)")
        print("|Id Produto|Nombre|Color|")
        for codigo, datos in self.inventario.items():
            print(f"{codigo:<6}{datos['nombre']:<12}{datos['color']:<12}")

    def mostrar_inventario_color(self):
        """Muestra solo el color de los productos disponibles."""
        print("\nINVENTARIO ACTUAL DISPONIBLE (Color)")
        print("  ||Color||    ")
        for datos in self.inventario.values():
            print(f"{datos['color']:<12}")

    def get_next_id(self):
        """Genera el siguiente ID de producto (flor)."""
        last_id = max([int(k) for k in self.inventario.keys()])
        new_id = str(last_id + 1).zfill(4)
        return new_id

    def get_total_inventory_info(self, low_stock_threshold=50):
        """Retorna información agregada del inventario."""
        total_items = len(self.inventario)
        total_stock = sum(item['stock'] for item in self.inventario.values())
        low_stock_items = {
            k: v for k, v in self.inventario.items() if v['stock'] < low_stock_threshold
        }
        return total_items, total_stock, low_stock_items

    def buscar_flor(self, busqueda):
        """Busca una flor por ID o por nombre."""
        # Búsqueda por ID
        flor = self.inventario.get(busqueda)
        if flor:
            print("\nFlor encontrada por ID:")
            print(f"ID: {busqueda}")
            print(f"Nombre: {flor['nombre']}")
            print(f"Color: {flor['color']}")
            print(f"Stock: {flor['stock']}")
            print(f"Precio: ${flor['precio']:.2f}")
            return

        # Búsqueda por Nombre
        encontradas = {k: v for k, v in self.inventario.items() if v['nombre'].lower() == busqueda.lower()}
        if encontradas:
            print(f"\nFlores encontradas con el nombre '{busqueda}':")
            print("ID      Nombre      Color       Stock      Precio")
            print("-------------------------------------------------")
            for codigo, datos in encontradas.items():
                print(f"{codigo:<6}{datos['nombre']:<12}{datos['color']:<12}{datos['stock']:<9}${datos['precio']:.2f}")
        else:
            print(f"No se encontraron flores con el ID o nombre '{busqueda}'.")

    def buscar_pedido_por_id(self, pedido_id):
        """Busca y muestra un pedido por su ID."""
        actual = self.pedidos.cabeza
        while actual:
            if actual.pedido["id"] == pedido_id:
                print("\nPedido encontrado:")
                print(f"ID Pedido: {actual.pedido['id']}")
                print(f"Cliente: {actual.pedido['cliente']['nombre']} ({actual.pedido['cliente']['pais']})")
                return actual.pedido
            actual = actual.siguiente
        return None

    def registrar_lote_nuevo_o_existente(self):
        """Registra un nuevo lote, actualizando stock y precio si ya existe la flor."""
        print("\n--- REGISTRO DE NUEVO LOTE ---")
        nombre = input("Ingrese el nombre de la flor: ").upper()
        color = input("Ingrese el color de la flor: ").upper()
        try:
            stock_a_agregar = int(input("Ingrese la cantidad de stock a agregar: "))
        except ValueError:
            print(" Cantidad no válida. Por favor, ingrese un número entero.")
            return

        # 1. Buscar si la flor (nombre + color) ya existe
        flor_encontrada_id = None
        for id_flor, datos in self.inventario.items():
            if datos['nombre'] == nombre and datos['color'] == color:
                flor_encontrada_id = id_flor
                break

        if flor_encontrada_id:
            # 2. Actualizar stock y precio (si existe)
            flor = self.inventario[flor_encontrada_id]
            stock_anterior = flor['stock']
            flor['stock'] += stock_a_agregar
            print(f"Precio actual de {nombre} - {color}: ${flor['precio']:.2f}")
            nuevo_precio_input = input("Ingrese el nuevo precio (o presione Enter para mantener el actual): ")

            if nuevo_precio_input:
                try:
                    flor['precio'] = float(nuevo_precio_input)
                except ValueError:
                    print(" Precio no válido. Se mantendrá el precio anterior.")

            self.historial.push(f"Stock de {flor_encontrada_id} aumentado en {stock_a_agregar}")
            self.movimientos.agregar(
                f"Entrada de Lote: {stock_a_agregar} unidades de {flor_encontrada_id} ({nombre} - {color})"
            )

            print("\n Resumen de Modificación de Inventario")
            print(f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("Tipo de Entrada: Actualización de Stock")
            print(f"Flor: {nombre} - {color}")
            print(f"Stock Anterior: {stock_anterior}")
            print(f"Cantidad Agregada: {stock_a_agregar}")
            print(f"Nuevo Stock: {flor['stock']}")
            print(f"Precio Actualizado: ${flor['precio']:.2f}")

        else:
            # 3. Crear nueva entrada (si no existe)
            nombres_encontrados = {k: v for k, v in self.inventario.items() if v['nombre'] == nombre}
            if nombres_encontrados:
                print(f"\nLa flor '{nombre}' ya existe, pero no con el color '{color}'.")
                print("Se creará una nueva entrada para este color.")

            new_id = self.get_next_id()
            precio = None
            try:
                precio_input = input("Ingrese el precio unitario del nuevo lote: ")
                precio = float(precio_input)
            except ValueError:
                print(" Precio no válido. Por favor, ingrese un número.")
                return

            self.inventario[new_id] = {
                "nombre": nombre, "tipo": "Flor", "color": color,
                "stock": stock_a_agregar, "precio": precio
            }
            self.historial.push(f"Se agregó nueva flor con ID {new_id}")
            self.movimientos.agregar(
                f"Registro de nuevo Lote: {stock_a_agregar} unidades de {new_id} ({nombre} - {color})"
            )

            print("\n Resumen de Nuevo Registro de Inventario")
            print(f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("Tipo de Entrada: Nuevo Lote")
            print(f"Flor: {nombre} - {color}")
            print(f"ID Asignado: {new_id}")
            print(f"Stock Inicial: {stock_a_agregar}")
            print(f"Precio: ${precio:.2f}")

    def actualizar_stock_inventario(self, codigo, nueva_cantidad, nuevo_precio=None):
        """Actualiza el stock y opcionalmente el precio de una flor por su código."""
        if codigo in self.inventario:
            flor = self.inventario[codigo]
            movimiento = f"Actualización de Inventario: {flor['stock']} -> {nueva_cantidad} de {codigo} ({flor['nombre']} - {flor['color']})"
            flor['stock'] = nueva_cantidad
            if nuevo_precio is not None:
                flor['precio'] = nuevo_precio
                movimiento += f" y precio a ${nuevo_precio:.2f}"

            self.movimientos.agregar(movimiento)
            self.historial.push(f"Stock/Precio de {codigo} actualizado.")
            print(f" Stock y precio de {codigo} actualizados.")
        else:
            print(" ID de flor no válido.")

    def registrar_pedido(self, pedido):
        """Agrega un nuevo pedido a la lista de pendientes."""
        self.pedidos.agregar(pedido)
        self.historial.push(f"Pedido registrado para {pedido['cliente']['nombre']}")
        return True, "Pedido registrado"

    def procesar_pedido(self):
        """Saca el primer pedido pendiente, verifica stock y lo prepara para envío."""
        pedido = self.pedidos.sacar_primero()
        if not pedido:
            return False, "No hay pedidos pendientes"

        # 1. Procesar pedidos de ramilletes
        if 'producto' in pedido:
            ramillete_nombre = pedido['producto']
            cantidad_ramilletes = pedido['cantidad']

            composicion = self.ramilletes_composicion.get(ramillete_nombre, {})
            if not composicion:
                self.pedidos.agregar(pedido)  # Devolver a la cola
                return False, f"Composición de ramillete '{ramillete_nombre}' no definida."

            # Verificar stock
            for nombre_flor, cantidad_base in composicion.items():
                flor_id = next((k for k, v in self.inventario.items() if v['nombre'] == nombre_flor), None)
                if not flor_id or self.inventario[flor_id]['stock'] < cantidad_base * cantidad_ramilletes:
                    self.pedidos.agregar(pedido)
                    return False, f"Stock insuficiente para crear {cantidad_ramilletes} ramilletes de '{ramillete_nombre}'. Falta '{nombre_flor}'."

            # Decrementar stock
            for nombre_flor, cantidad_base in composicion.items():
                flor_id = next((k for k, v in self.inventario.items() if v['nombre'] == nombre_flor), None)
                self.inventario[flor_id]['stock'] -= cantidad_base * cantidad_ramilletes

            pedido["estado"] = "listo para envío"
            self.envios.encolar(pedido, pedido["cliente"]["pais"])
            self.historial.push(f"Pedido de ramilletes procesado y agregado a envíos. ID: {pedido['id']}")
            return True, pedido

        # 2. Procesar pedidos de flores individuales
        elif 'items' in pedido:
            # Verificar stock
            for item_id, cantidad in pedido['items'].items():
                if item_id not in self.inventario or self.inventario[item_id]['stock'] < cantidad:
                    self.pedidos.agregar(pedido)  # Devolver el pedido
                    return False, f"Stock insuficiente para {self.inventario.get(item_id, {}).get('nombre', 'Desconocido')}"

            # Decrementar stock
            for item_id, cantidad in pedido['items'].items():
                self.inventario[item_id]['stock'] -= cantidad

            pedido["estado"] = "listo para envío"
            self.envios.encolar(pedido, pedido["cliente"]["pais"])
            self.historial.push(f"Pedido {pedido['id']} procesado y agregado a envíos")
            return True, pedido

        return False, "Estructura de pedido no válida."

    def enviar(self):
        """Despacha el siguiente envío pendiente (priorizando internacional)."""
        envio = self.envios.desencolar()
        if not envio:
            return False, "No hay envíos pendientes"
        envio["estado"] = "enviado"
        self.historial.push(f"Pedido enviado a {envio['cliente']['nombre']}")
        return True, envio

    def eliminar_pedido(self, cliente):
        """Elimina un pedido por el nombre del cliente."""
        if self.pedidos.eliminar_por_cliente(cliente):
            self.historial.push(f"Pedido eliminado de {cliente}")
            return True
        return False

    def modificar_pedido(self, pedido_id, nuevos_items):
        """Modifica los items de un pedido por su ID."""
        if self.pedidos.modificar_pedido(pedido_id, nuevos_items):
            self.historial.push(f"Pedido {pedido_id} modificado")
            return True
        return False

    def mostrar_movimientos(self):
        """Retorna la lista de movimientos de inventario."""
        return self.movimientos.listar()


# Funciones Interactivas y Menús

def registrar_pedido_interactivo(sistema):
    """Función interactiva para la creación de nuevos pedidos."""
    print("\n----- CREAR NUEVO PEDIDO -----")

    # Datos cliente
    cliente = {}
    cliente["nombre"] = input("Nombre: ")
    cliente["email"] = input("Email: ")
    cliente["telefono"] = input("Teléfono: ")
    cliente["pais"] = input("País de destino (ej: Ecuador/Internacional): ")

    # Opciones de ramilletes
    ramilletes = {
        "1": {"nombre": "Premium (24 flores)", "precio": 99.99},
        "2": {"nombre": "Clásico (18 flores)", "precio": 69.99},
        "3": {"nombre": "Pequeño (12 flores)", "precio": 49.99},
        "4": {"nombre": "Mini (6 flores)", "precio": 29.99},
    }

    print("\nSeleccione ramilletes:")
    for k, v in ramilletes.items():
        print(f"{k}. {v['nombre']} - ${v['precio']:.2f}")

    tipo = input("Seleccione tipo de ramillete (1-4): ")
    if tipo not in ramilletes:
        print("Tipo de ramillete no válido.")
        return

    try:
        cantidad = int(input("Cantidad: "))
    except ValueError:
        print(" Cantidad no válida.")
        return

    # Personalización (simplificada en este código para fines de demostración)
    personalizado = input("¿Desea personalizar los ramilletes? (s/n): ").lower()
    flores_personalizadas = []
    colores_personalizados = []

    if personalizado == "s":
        print("\n----- PERSONALIZACIÓN DE RAMILLETE -----")

        # Obtener tipos de flores y colores desde el inventario en tiempo real
        tipos_flores_disponibles = sorted(list(set(item['nombre'] for item in sistema.inventario.values())))
        colores_disponibles = sorted(list(set(item['color'] for item in sistema.inventario.values())))

        print("Seleccione tipos de flores disponibles:")
        for i, flor in enumerate(tipos_flores_disponibles, 1):
            print(f"{i}. {flor}")
        seleccion_flores = input("Ingrese los números de las flores separados por coma: ")

        try:
            indices_flores = [int(x.strip()) - 1 for x in seleccion_flores.split(',') if x.strip()]
            flores_personalizadas = [
                tipos_flores_disponibles[i]
                for i in indices_flores if 0 <= i < len(tipos_flores_disponibles)
            ]
        except (ValueError, IndexError):
            print(" Selección de flores no válida.")

        print("\nSeleccione colores disponibles:")
        for i, color in enumerate(colores_disponibles, 1):
            print(f"{i}. {color}")
        seleccion_colores = input("Ingrese los números de los colores separados por coma: ")

        try:
            indices_colores = [int(x.strip()) - 1 for x in seleccion_colores.split(',') if x.strip()]
            colores_personalizados = [
                colores_disponibles[i]
                for i in indices_colores if 0 <= i < len(colores_disponibles)
            ]
        except (ValueError, IndexError):
            print(" Selección de colores no válida.")

    notas = input("\nNotas adicionales: ")
    direccion = input("Dirección de envío: ")
    fecha_entrega = input("Fecha de entrega deseada (DD/MM/AAAA): ")

    # Generación de ID
    pedido_id = f"#P-{random.randint(1000, 9999)}"

    # Calcular costo
    costo_unitario = ramilletes[tipo]["precio"]
    total = costo_unitario * cantidad

    # Construir pedido
    pedido = {
        "id": pedido_id,
        "cliente": cliente,
        "producto": ramilletes[tipo]["nombre"],
        "cantidad": cantidad,
        "personalizado": personalizado == "s",
        "flores": flores_personalizadas,
        "colores": colores_personalizados,
        "notas": notas,
        "direccion": direccion,
        "fecha_entrega": fecha_entrega,
        "estado": "Pendiente",
        "total": total
    }

    # Mostrar resumen
    print("\nGenerando pedido...")
    print("Resumen del pedido:")
    print(f"ID asignado: {pedido_id}")
    print(f"Cliente: {cliente['nombre']}")
    print(f"Productos: {cantidad}x {ramilletes[tipo]['nombre']} {'(Personalizado)' if personalizado=='s' else ''}")
    if flores_personalizadas:
        print("Flores:", ", ".join([f for f in flores_personalizadas]))
    if colores_personalizados:
        print("Colores:", ", ".join([c for c in colores_personalizados]))
    print(f"Fecha de entrega: {fecha_entrega}")
    print(f"Estado: {pedido['estado']}")
    print(f"Total: ${total:.2f}")

    confirmar = input("¿Confirmar pedido? (s/n): ").lower()
    if confirmar == "s":
        sistema.registrar_pedido(pedido)
        print(f" Pedido {pedido_id} creado exitosamente!")
    else:
        print(" Pedido cancelado.")


def menu_pedidos(sistema):
    """Módulo de gestión de pedidos."""
    while True:
        print("\n--- MÓDULO DE GESTIÓN DE PEDIDOS ---")
        print("1. Crear un nuevo pedido")
        print("2. Modificar pedido existente")
        print("3. Eliminar pedido")
        print("4. Buscar pedido por ID")
        print("5. Listar pedidos pendientes")
        print("6. Volver")
        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            registrar_pedido_interactivo(sistema)

        elif opcion == "2":
            pedido_id = input("Ingrese el ID del pedido a modificar (formato #P-XXXX): ")
            pedido = sistema.buscar_pedido_por_id(pedido_id)

            if not pedido:
                print(" No se encontró un pedido con ese ID.")
            else:
                print("\n--- DATOS ACTUALES DEL PEDIDO ---")
                print(f"ID Pedido: {pedido['id']}")
                print(f"Cliente: {pedido['cliente']['nombre']} ({pedido['cliente']['pais']})")
                if "items" in pedido:
                    print("Items:")
                    for item_id, cantidad in pedido['items'].items():
                        nombre = sistema.inventario.get(item_id, {}).get('nombre', 'Desconocido')
                        color = sistema.inventario.get(item_id, {}).get('color', 'Desconocido')
                        print(f"  - {cantidad} x {nombre} - {color} (ID: {item_id})")
                elif "producto" in pedido:
                    print(f"Producto: {pedido['cantidad']} x {pedido['producto']}")
                print(f"Estado: {pedido['estado']}\n")

                # Proceso de modificación: crear nueva lista de items
                nuevos_items = {}
                while True:
                    sistema.mostrar_inventario()
                    item_id = input("Ingrese el ID de la flor a agregar/modificar (o 'fin' para terminar): ")
                    if item_id.lower() == 'fin':
                        break
                    if item_id in sistema.inventario:
                        try:
                            cantidad = int(input(f"Cantidad de {sistema.inventario[item_id]['nombre']} (Stock actual: {sistema.inventario[item_id]['stock']}): "))
                            nuevos_items[item_id] = cantidad
                        except ValueError:
                            print(" Cantidad no válida.")
                    else:
                        print(" ID de flor no válido.")

                if nuevos_items:
                    if sistema.modificar_pedido(pedido_id, nuevos_items):
                        print("\nPedido modificado exitosamente.")

                        # Mostrar nuevos datos
                        pedido_modificado = sistema.buscar_pedido_por_id(pedido_id)
                        if pedido_modificado:
                            print("\n--- NUEVOS DATOS DEL PEDIDO ---")
                            print(f"ID Pedido: {pedido_modificado['id']}")
                            print(f"Cliente: {pedido_modificado['cliente']['nombre']} ({pedido_modificado['cliente']['pais']})")
                            if "items" in pedido_modificado:
                                print("Items:")
                                for item_id, cantidad in pedido_modificado['items'].items():
                                    nombre = sistema.inventario.get(item_id, {}).get('nombre', 'Desconocido')
                                    color = sistema.inventario.get(item_id, {}).get('color', 'Desconocido')
                                    print(f"  - {cantidad} x {nombre} - {color} (ID: {item_id})")
                            print(f"Estado: {pedido_modificado['estado']}\n")
                    else:
                        print(" No se pudo modificar el pedido.")
                else:
                    print(" No se hicieron cambios en el pedido.")

        elif opcion == "3":
            cliente = input("Ingrese el nombre del cliente del pedido a eliminar: ")
            if sistema.eliminar_pedido(cliente):
                print(" Pedido eliminado exitosamente.")
            else:
                print(" No se encontró un pedido para ese cliente.")

        elif opcion == "4":
            pedido_id = input("Ingrese el ID del pedido a buscar (formato #P-XXXX): ")
            pedido = sistema.buscar_pedido_por_id(pedido_id)
            if not pedido:
                print(" No se encontró un pedido con ese ID.")

        elif opcion == "5":
            print("\n--- PEDIDOS PENDIENTES ---")
            pedidos_pendientes = sistema.pedidos.listar()
            if not pedidos_pendientes:
                print("No hay pedidos pendientes.")
            else:
                for pedido in pedidos_pendientes:
                    print(f"ID Pedido: {pedido['id']}")
                    print(f"Cliente: {pedido['cliente']['nombre']} ({pedido['cliente']['pais']})")
                    if "items" in pedido:
                        print("Items:")
                        for item_id, cantidad in pedido['items'].items():
                            nombre = sistema.inventario.get(item_id, {}).get('nombre', 'Desconocido')
                            color = sistema.inventario.get(item_id, {}).get('color', 'Desconocido')
                            print(f"  - {cantidad} x {nombre} - {color} (ID: {item_id})")
                    elif "producto" in pedido:
                        print(f"Producto: {pedido['cantidad']} x {pedido['producto']}")
                        if pedido['personalizado']:
                            print(f"  Flores: {', '.join(pedido['flores'])}")
                            print(f"  Colores: {', '.join(pedido['colores'])}")
                    print(f"Estado: {pedido['estado']}\n")

        elif opcion == "6":
            break
        else:
            print(" Opción no válida. Por favor, intente de nuevo.")


def menu_logistica(sistema):
    """Módulo de logística y envíos."""
    while True:
        print("\n--- MÓDULO DE LOGÍSTICA Y ENVÍOS ---")
        print("1. Procesar siguiente pedido (Prepara el paquete)")
        print("2. Despachar siguiente envío (Sale a ruta)")
        print("3. Ver envíos listos pendientes de despacho")
        print("4. Volver al menú principal")
        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            print("\nProcesando el pedido más antiguo...")
            exito, resultado = sistema.procesar_pedido()
            if exito:
                print(f" Pedido {resultado['id']} del cliente {resultado['cliente']['nombre']} procesado y listo para envío.")
            else:
                print(f" {resultado}")

        elif opcion == "2":
            print("\nDespachando el siguiente envío (Priorizando Internacional)...")
            exito, resultado = sistema.enviar()
            if exito:
                print(f" Envío para el cliente {resultado['cliente']['nombre']} despachado.")
            else:
                print(f" {resultado}")

        elif opcion == "3":
            envios_pendientes = sistema.envios.listar()
            if not envios_pendientes:
                print("No hay envíos pendientes.")
            else:
                print("\n--- ENVÍOS PENDIENTES ---")
                for envio in envios_pendientes:
                    print(f"ID Pedido: {envio['id']}")
                    print(f"Cliente: {envio['cliente']['nombre']} ({envio['cliente']['pais']})")
                    print(f"Estado: {envio['estado']}\n")

        elif opcion == "4":
            break
        else:
            print(" Opción no válida. Por favor, intente de nuevo.")


def menu_inventario(sistema):
    """Módulo de gestión de inventario."""
    while True:
        print("\n--- MÓDULO DE INVENTARIO DE FLORES ---")
        print("1. Ver inventario completo y resumen")
        print("2. Buscar flor por ID o nombre")
        print("3. Registrar nuevo lote (Agregar stock o nueva flor)")
        print("4. Actualizar stock y precio de flor existente (por ID)")
        print("5. Ver movimientos de inventario")
        print("6. Volver al menú principal")
        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            total_items, total_stock, low_stock_items = sistema.get_total_inventory_info()
            print("\n===== REPORTE DE INVENTARIO =====")
            print(f"Cantidad Total de Productos Únicos: {total_items}")
            print(f"Cantidad Total de Flores en Stock: {total_stock}\n")

            sistema.mostrar_inventario()

            print("\n--- FLORES CON STOCK BAJO---")
            if low_stock_items:
                for codigo, datos in low_stock_items.items():
                    print(f"ID: {codigo:<5} Nombre: {datos['nombre']:<10} Color: {datos['color']:<10} Stock: {datos['stock']}")
            else:
                print("No hay flores con stock bajo. ¡Inventario saludable! ")

        elif opcion == "2":
            busqueda = input("Ingrese el ID o nombre de la flor a buscar: ")
            sistema.buscar_flor(busqueda)

        elif opcion == "3":
            sistema.registrar_lote_nuevo_o_existente()

        elif opcion == "4":
            sistema.mostrar_inventario_nombre()
            codigo = input("Ingrese el ID de la flor a actualizar: ")

            # Validar si el ID existe
            if codigo not in sistema.inventario:
                print(" ID de flor no válido.")
                continue

            try:
                nueva_cantidad = int(input("Ingrese la nueva cantidad de stock: "))
                cambiar_precio = input("¿Desea actualizar el precio? (s/n): ").lower()
                if cambiar_precio == 's':
                    nuevo_precio = float(input("Ingrese el nuevo precio: "))
                    sistema.actualizar_stock_inventario(codigo, nueva_cantidad, nuevo_precio)
                else:
                    sistema.actualizar_stock_inventario(codigo, nueva_cantidad)
            except ValueError:
                print(" Entrada no válida. El stock debe ser un número entero y el precio un número.")

        elif opcion == "5":
            print("\n--- HISTORIAL DE MOVIMIENTOS DE INVENTARIO (Últimos Registros) ---")
            movimientos = sistema.mostrar_movimientos()
            if not movimientos:
                print("No hay movimientos registrados.")
            else:
                for movimiento in movimientos:
                    print(movimiento)

        elif opcion == "6":
            break
        else:
            print(" Opción no válida. Por favor, intente de nuevo.")


def menu():
    """Menú principal del Sistema de Gestión de Pedidos."""
    sistema = SistemaPedidos()

    while True:
        ahora = datetime.datetime.now()
        fecha = ahora.strftime("%d/%m/%Y")
        hora = ahora.strftime("%H:%M:%S")
        print("\n===== SISTEMA DE GESTIÓN DE PEDIDOS FLORAEXPORT =====")
        print(f"Fecha: {fecha} - Hora: {hora}")
        print("\nSeleccione un módulo:")
        print("1. Módulo de Gestión de Pedidos")
        print("2. Módulo de Inventario de Flores")
        print("3. Módulo de Logística y Envíos")
        print("4. Salir")
        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            menu_pedidos(sistema)
        elif opcion == "2":
            menu_inventario(sistema)
        elif opcion == "3":
            menu_logistica(sistema)
        elif opcion == "4":
            print("Saliendo del sistema...")
            break
        else:
            print(" Opción no válida")


if __name__ == "__main__":
    menu()