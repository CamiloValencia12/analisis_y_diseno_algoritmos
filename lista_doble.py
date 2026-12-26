#Lista doblemente enlazada de clientes


class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.anterior = None
        self.siguiente = None


class ListaDoble:
    def __init__(self):
        self.cabeza = None
        self.cola = None
        self.tamano = 0

    def __len__(self):
        return self.tamano

    def insertar_final(self, dato):
        #Theta(1) gracias al puntero a la cola
        nuevo = Nodo(dato)
        if self.cola is None:
            self.cabeza = self.cola = nuevo
        else:
            nuevo.anterior = self.cola
            self.cola.siguiente = nuevo
            self.cola = nuevo
        self.tamano += 1
        return nuevo

    def buscar(self, documento):
        actual = self.cabeza
        while actual is not None and actual.dato["documento"] != documento:
            actual = actual.siguiente
        return actual

    def eliminar(self, nodo):
        #Desenlaza un nodo de esta lista. Theta(1) si ya se tiene el nodo
        if nodo.anterior is None:
            self.cabeza = nodo.siguiente
        else:
            nodo.anterior.siguiente = nodo.siguiente
        if nodo.siguiente is None:
            self.cola = nodo.anterior
        else:
            nodo.siguiente.anterior = nodo.anterior
        nodo.anterior = nodo.siguiente = None
        self.tamano -= 1

    def adelante(self):
        actual = self.cabeza
        while actual is not None:
            yield actual.dato
            actual = actual.siguiente

    def atras(self):
        actual = self.cola
        while actual is not None:
            yield actual.dato
            actual = actual.anterior
