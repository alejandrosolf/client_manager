import csv
import config


class Cliente:
    """Clase para la estructura de cada cliente, ahora con edad y género"""
    # Se añaden valores por defecto para mantener la compatibilidad con datos viejos
    def __init__(self, dni, nombre, apellido, edad="N/A", genero="N/A"):
        self.dni = dni
        self.nombre = nombre
        self.apellido = apellido
        self.edad = edad
        self.genero = genero

    def __str__(self):
        return f"({self.dni}) {self.nombre} {self.apellido} ({self.edad}, {self.genero})"

class Clientes:
    """Clase para manejar la informacion de cada cliente"""

    lista = []
    # Lógica de carga adaptada para manejar 3 o 5 campos
    with open(config.DATABASE_PATH, newline='\n', encoding='utf-8') as fichero:
        reader = csv.reader(fichero, delimiter=',')
        for row in reader:
            if len(row) == 5:
                dni, nombre, apellido, edad, genero = row
            elif len(row) == 3: # Compatibilidad con datos existentes
                dni, nombre, apellido = row
                edad, genero = "N/A", "N/A"
            else:
                continue 
            
            cliente = Cliente(dni, nombre, apellido, edad, genero)
            lista.append(cliente)

    @staticmethod
    def buscar(dni):
        """Metodo para buscar por dni"""
        for cliente in Clientes.lista:
            if cliente.dni == dni:
                return cliente

    @staticmethod
    def crear(dni, nombre, apellido, edad, genero):
        """Metodo para crear un cliente con 5 campos."""
        cliente = Cliente(dni, nombre, apellido, edad, genero)
        Clientes.lista.append(cliente)
        Clientes.guardar()
        return cliente

    @staticmethod
    def modificar(dni, nombre, apellido, edad, genero):
        """Metodo para modificar la informacion de un cliente (5 campos)."""
        for indice, cliente in enumerate(Clientes.lista):
            if cliente.dni == dni:
                Clientes.lista[indice].nombre = nombre
                Clientes.lista[indice].apellido = apellido
                Clientes.lista[indice].edad = edad
                Clientes.lista[indice].genero = genero
                Clientes.guardar()
                return Clientes.lista[indice]

    @staticmethod
    def borrar(dni):
        """Metodo para borrar un cliete por dni"""
        for indice, cliente in enumerate(Clientes.lista):
            if cliente.dni == dni:
                cliente = Clientes.lista.pop(indice)
                Clientes.guardar()
                return cliente


    @staticmethod
    def guardar():
        """Metodo para guardar datos en el csv (ahora guarda 5 campos)."""
        with open(config.DATABASE_PATH, 'w', newline='\n', encoding='utf-8') as fichero:
            writer = csv.writer(fichero, delimiter=',')
            for cliente in Clientes.lista:
                # Escribir los 5 campos
                writer.writerow((cliente.dni, cliente.nombre, cliente.apellido, cliente.edad, cliente.genero))
