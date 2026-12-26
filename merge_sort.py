#Merge Sort propio (divide y venceras) y exportacion a CSV
import csv
import unicodedata


def merge_sort(elementos, clave=lambda x: x, contador=None):
    #Devuelve una lista nueva ordenada. contador[0] acumula comparaciones
    if len(elementos) <= 1:
        return list(elementos)
    medio = len(elementos) // 2
    izquierda = merge_sort(elementos[:medio], clave, contador)
    derecha = merge_sort(elementos[medio:], clave, contador)
    return mezclar(izquierda, derecha, clave, contador)


def mezclar(izquierda, derecha, clave, contador):
    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        if contador is not None:
            contador[0] += 1
        if clave(izquierda[i]) <= clave(derecha[j]):  # <= lo hace estable
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def sin_tildes(texto):
  
    texto = texto.lower().replace("ñ", "n~")
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def clave_nombre(cliente):
    return sin_tildes(cliente["apellidos"]), sin_tildes(cliente["nombre"])


def exportar_csv(filas, ruta, columnas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:  # utf-8-sig: tildes en Excel
        escritor = csv.DictWriter(archivo, fieldnames=columnas, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(filas)
