#BUsqueda lineal y binaria con conteo de pasos (1 paso = 1 elemento examinado)


def busqueda_lineal(lista, documento):
    #recorre la lista doble desde la cabeza. Devuelve (nodo o None, pasos)
    actual = lista.cabeza
    pasos = 0
    while actual is not None:
        pasos += 1
        if actual.dato["documento"] == documento:
            return actual, pasos
        actual = actual.siguiente
    return None, pasos


def busqueda_binaria(arreglo, objetivo):
    #el arreglo debe estar ordenado, devuelve (indice o -1, pasos)
    izquierda, derecha = 0, len(arreglo) - 1
    pasos = 0
    while izquierda <= derecha:
        pasos += 1
        medio = (izquierda + derecha) // 2
        if arreglo[medio] == objetivo:
            return medio, pasos
        if arreglo[medio] < objetivo:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    return -1, pasos
