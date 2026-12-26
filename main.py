# menu principal
import math
from pathlib import Path

import experimentos
import repositorio
from busquedas import busqueda_binaria, busqueda_lineal
from db.crear_bd import RUTA_BD, crear_bd
from lista_doble import ListaDoble
from merge_sort import clave_nombre, exportar_csv, merge_sort

SALIDA = Path(__file__).resolve().parent / "salida"

MENU = """
========== BANCO UV ==========
 1. Listar clientes (cabeza -> cola)
 2. Listar clientes (cola -> cabeza)
 3. Consultar cliente y saldos
 4. Agregar cliente
 5. Agregar cuenta a un cliente
 6. Eliminar cliente
 7. Busqueda lineal por documento
 8. Busqueda binaria por documento
 9. Ordenar clientes (Merge Sort) y exportar CSV
10. Ordenar cuentas por saldo y exportar CSV
11. Depositar o retirar
12. Historial de una cuenta
13. Experimento de complejidad
14. Regenerar la base de datos
 0. Salir
"""


def pedir(mensaje, valido=bool, error="Dato no valido."):
    while True:
        texto = input(mensaje).strip()
        if valido(texto):
            return texto
        print(error)


def es_numero(texto):
    return texto.isascii() and texto.isdigit() and len(texto) <= 12


def pedir_documento():
    return pedir("Documento: ", es_numero, "Escriba solo numeros (maximo 12).")


def pedir_tipo():
    return pedir("Tipo (AHORROS/CORRIENTE): ",
                 lambda t: t.upper() in ("AHORROS", "CORRIENTE")).upper()


def pedir_valor(mensaje):
    return int(pedir(mensaje, es_numero, "Escriba un numero entero sin puntos."))


def confirmar(mensaje):
    return pedir(f"{mensaje} (s/n): ", lambda t: t.lower() in ("s", "n"),
                 "Responda s o n.").lower() == "s"


def cargar_lista(conexion):
    lista = ListaDoble()
    for cliente in repositorio.cargar_clientes(conexion):
        lista.insertar_final(cliente)
    return lista


def linea(cliente):
    return f"{cliente['documento']:>12}  {cliente['nombre']} {cliente['apellidos']}"


def mostrar_cliente(conexion, cliente):
    print(linea(cliente))
    for cuenta in repositorio.cuentas_de(conexion, cliente["id"]):
        print(f"      Cuenta {cuenta['numero']}  {cuenta['tipo']:<9}  ${cuenta['saldo']:,}")


def buscar_nodo(lista):
    nodo = lista.buscar(pedir_documento())
    if nodo is None:
        print("Cliente no encontrado.")
    return nodo


def agregar_cliente(conexion, lista):
    documento = pedir_documento()
    if lista.buscar(documento):
        print("Ya existe un cliente con ese documento.")
        return
    nombre = pedir("Nombre: ")
    apellidos = pedir("Apellidos: ")
    cliente = repositorio.crear_cliente(
        conexion, documento, nombre, apellidos, pedir_tipo(), pedir_valor("Saldo inicial: "))
    lista.insertar_final(cliente)
    print("Cliente agregado a la base de datos y a la lista.")


def eliminar_cliente(conexion, lista):
    nodo = buscar_nodo(lista)
    if nodo is None:
        return
    mostrar_cliente(conexion, nodo.dato)
    if not confirmar("¿Eliminar este cliente y todas sus cuentas?"):
        print("Eliminacion cancelada.")
        return
    repositorio.eliminar_cliente(conexion, nodo.dato["id"])
    lista.eliminar(nodo)
    print("Cliente eliminado.")


def buscar_lineal(conexion, lista):
    nodo, pasos = busqueda_lineal(lista, pedir_documento())
    print(f"Pasos: {pasos}  |  n = {len(lista)}")
    if nodo:
        mostrar_cliente(conexion, nodo.dato)
    else:
        print("No encontrado.")


def buscar_binaria(conexion, lista):
    # Preparar el arreglo ordenado cuesta Theta(n log n); la busqueda, O(log n).
    ordenados = merge_sort(list(lista.adelante()), clave=lambda c: c["documento"])
    documentos = [c["documento"] for c in ordenados]
    indice, pasos = busqueda_binaria(documentos, pedir_documento())
    n = len(documentos)
    maximo = math.floor(math.log2(n)) + 1 if n else 0
    print(f"Pasos: {pasos}  |  n = {n}  |  maximo teorico = {maximo}")
    if indice >= 0:
        mostrar_cliente(conexion, ordenados[indice])
    else:
        print("No encontrado.")


def ordenar_clientes(lista):
    contador = [0]
    ordenados = merge_sort(list(lista.adelante()), clave_nombre, contador)
    ruta = SALIDA / "clientes_ordenados.csv"
    exportar_csv(ordenados, ruta, ["documento", "apellidos", "nombre"])
    for cliente in ordenados[:10]:
        print(linea(cliente))
    print(f"... {len(ordenados)} clientes, {contador[0]} comparaciones. CSV: {ruta}")


def ordenar_cuentas(conexion):
    ordenadas = merge_sort(repositorio.todas_las_cuentas(conexion), clave=lambda c: c["saldo"])
    ruta = SALIDA / "cuentas_por_saldo.csv"
    exportar_csv(ordenadas, ruta,
                 ["numero", "tipo", "saldo", "documento", "apellidos", "nombre"])
    print(f"{len(ordenadas)} cuentas ordenadas por saldo. CSV: {ruta}")


def depositar_o_retirar(conexion):
    numero = pedir("Numero de cuenta: ", es_numero)
    tipo = pedir("Operacion (DEPOSITO/RETIRO): ",
                 lambda t: t.upper() in ("DEPOSITO", "RETIRO")).upper()
    try:
        repositorio.mover_dinero(conexion, numero, tipo, pedir_valor("Valor: "))
        print("Operacion realizada.")
    except ValueError as error:
        print(error)


def ver_historial(conexion):
    movimientos = repositorio.historial(conexion, pedir("Numero de cuenta: ", es_numero))
    if not movimientos:
        print("Sin movimientos.")
    for m in movimientos:
        print(f"{m['fecha']}  {m['tipo']:<8}  ${m['valor']:,}")


def main():
    if not RUTA_BD.exists():
        crear_bd()
    conexion = repositorio.conectar(RUTA_BD)
    lista = cargar_lista(conexion)
    while True:
        print(MENU)
        opcion = input("Opcion: ").strip()
        if opcion == "0":
            break
        elif opcion in ("1", "2"):
            recorrido = lista.adelante() if opcion == "1" else lista.atras()
            for cliente in recorrido:
                print(linea(cliente))
            print(f"Total: {len(lista)}")
        elif opcion == "3":
            nodo = buscar_nodo(lista)
            if nodo:
                mostrar_cliente(conexion, nodo.dato)
        elif opcion == "4":
            agregar_cliente(conexion, lista)
        elif opcion == "5":
            nodo = buscar_nodo(lista)
            if nodo:
                numero = repositorio.crear_cuenta(
                    conexion, nodo.dato["id"], pedir_tipo(), pedir_valor("Saldo inicial: "))
                print(f"Cuenta {numero} creada.")
        elif opcion == "6":
            eliminar_cliente(conexion, lista)
        elif opcion == "7":
            buscar_lineal(conexion, lista)
        elif opcion == "8":
            buscar_binaria(conexion, lista)
        elif opcion == "9":
            ordenar_clientes(lista)
        elif opcion == "10":
            ordenar_cuentas(conexion)
        elif opcion == "11":
            depositar_o_retirar(conexion)
        elif opcion == "12":
            ver_historial(conexion)
        elif opcion == "13":
            experimentos.mostrar()
        elif opcion == "14":
            if confirmar("Se perderan los cambios. ¿Continuar?"):
                conexion.close()
                crear_bd()
                conexion = repositorio.conectar(RUTA_BD)
                lista = cargar_lista(conexion)
                print("Base de datos regenerada.")
        else:
            print("Opcion no valida.")
    conexion.close()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma terminado.")
