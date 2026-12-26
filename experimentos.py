#Compara los pasos medidos con la prediccion teorica
import math
import random

from busquedas import busqueda_binaria, busqueda_lineal
from lista_doble import ListaDoble
from merge_sort import merge_sort

TAMANOS = [50, 100, 1000, 10000, 100000]


def medir(n):
    documentos = [f"{i:08d}" for i in range(n)]
    lista = ListaDoble()
    for documento in documentos:
        lista.insertar_final({"documento": documento})
    ausente = "99999999"  # peor caso: no existe y es mayor que todos
    _, lineal = busqueda_lineal(lista, ausente)
    _, binaria = busqueda_binaria(documentos, ausente)
    desordenados = documentos[:]
    random.Random(n).shuffle(desordenados)
    contador = [0]
    merge_sort(desordenados, contador=contador)
    return lineal, binaria, contador[0]


def mostrar():
    print(f"{'n':>7} | {'lineal':>7} | {'binaria':>7} | {'log2(n)':>7} | "
          f"{'merge':>8} | {'n·log2(n)':>10}")
    print("-" * 61)
    for n in TAMANOS:
        lineal, binaria, merge = medir(n)
        print(f"{n:>7} | {lineal:>7} | {binaria:>7} | {math.log2(n):>7.2f} | "
              f"{merge:>8} | {n * math.log2(n):>10.0f}")


if __name__ == "__main__":
    mostrar()
