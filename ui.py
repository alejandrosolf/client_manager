from tkinter import *
import helpers
from tkinter import ttk
import database as db
from tkinter.messagebox import askokcancel, WARNING, showinfo
from datetime import datetime

class CenterWidgetMixin:
    """Clase para centrar la ventana"""
    def center(self):
        """Metodo para centrar la ventana"""
        self.update()
        w = self.winfo_width()
        h = self.winfo_height()
        ws = self.winfo_screenwidth()
        hs = self.winfo_screenheight()
        x = int(ws/2 - w/2)
        y = int(hs/2 - h/2)
        self.geometry(f'{w}x{h}+{x}+{y}')

class CreateClientWindow(Toplevel, CenterWidgetMixin):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Crear cliente")
        self.build()
        self.center()
        self.transient(parent) # lockear ventana pricipal
        self.grab_set() # lockear ventana principal

    def build(self):
        # Frame de entradas principales
        frame_inputs = Frame(self)
        frame_inputs.pack(padx=20, pady=10)

        # Labels de DNI, Nombre, Apellido
        Label(frame_inputs, text='DNI (2 ints y 1 upper char)').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        Label(frame_inputs, text='Nombre').grid(row=0, column=1, padx=5, pady=5, sticky='w')
        Label(frame_inputs, text='Apellido').grid(row=0, column=2, padx=5, pady=5, sticky='w')

        # Entries de DNI, Nombre, Apellido
        self.dni = Entry(frame_inputs)
        self.dni.grid(row=1, column=0, padx=5, pady=5)
        self.dni.bind('<KeyRelease>', lambda event: self.validate(event, 0)) # Mantiene validación DNI
        self.nombre = Entry(frame_inputs)
        self.nombre.grid(row=1, column=1, padx=5, pady=5)
        # Nombre no tiene validación, solo refresca el estado del botón
        self.nombre.bind('<KeyRelease>', lambda event: self.check_validation_state()) 
        self.apellido = Entry(frame_inputs)
        self.apellido.grid(row=1, column=2, padx=5, pady=5)
        # Apellido no tiene validación, solo refresca el estado del botón
        self.apellido.bind('<KeyRelease>', lambda event: self.check_validation_state()) 
        
        # --- Widgets Intermedios ---

        # 1. Spinbox (Edad)
        Label(frame_inputs, text='Edad (20-100)').grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.edad_var = StringVar(value='20')
        self.edad = Spinbox(frame_inputs, from_=20, to=100, textvariable=self.edad_var, wrap=True)
        self.edad.grid(row=3, column=0, padx=5, pady=5, sticky='ew')
        # Edad no tiene validación, solo refresca el estado del botón
        self.edad.bind('<KeyRelease>', lambda event: self.check_validation_state())
        self.edad.bind('<<Increment>>', lambda event: self.check_validation_state())
        self.edad.bind('<<Decrement>>', lambda event: self.check_validation_state())
        
        # 2. Radiobutton (Género)
        Label(frame_inputs, text='Género').grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky='w')
        frame_genero = Frame(frame_inputs)
        frame_genero.grid(row=3, column=1, columnspan=2, padx=5, pady=5, sticky='w')
        self.genero_var = StringVar(value='M')
        
        Radiobutton(frame_genero, text='Masculino', variable=self.genero_var, value='M').pack(side=LEFT, padx=5)
        Radiobutton(frame_genero, text='Femenino', variable=self.genero_var, value='F').pack(side=LEFT, padx=5)
        Radiobutton(frame_genero, text='Otro', variable=self.genero_var, value='O').pack(side=LEFT, padx=5)
        
        # --- Frame de Botones ---
        frame_buttons = Frame(self)
        frame_buttons.pack(pady=10)

        self.crear = Button(frame_buttons, text='Crear', command=self.create_client)
        self.crear.configure(state=DISABLED)
        self.crear.grid(row=0, column=0, padx=5)
        
        # Botón para Limpieza de Formulario
        Button(frame_buttons, text='Limpiar Formulario', command=self.clear_form_confirm).grid(row=0, column=1, padx=5)

        Button(frame_buttons, text='Cancelar', command=self.close).grid(row=0, column=2, padx=5)

        self.validaciones = [0] # Solo se necesita el estado del DNI
        self.check_validation_state()
        self.dni = self.dni
        self.nombre = self.nombre
        self.apellido = self.apellido

    def check_validation_state(self):
        """Comprueba si el DNI es válido para habilitar el botón."""
        # El estado del botón solo depende de la validación del DNI (índice 0)
        all_valid = self.validaciones[0]
        self.crear.configure(state=NORMAL if all_valid else DISABLED)

    def validate(self, event, index):
        """Valida SOLO el DNI."""
        valor = event.widget.get()
        
        # Solo DNI (index == 0) usa helpers.validar_dni
        if index == 0:
            valido = helpers.validar_dni(valor, db.Clientes.lista)
        else:
            # Para Nombre y Apellido (índices 1 y 2), siempre es válido para efectos del botón
            valido = True 
            
        # El color solo se aplica al widget que tiene la validación activa (DNI)
        if index == 0:
            event.widget.configure({'bg': 'Green' if valido else 'Red'})
            self.validaciones[0] = valido
        
        self.check_validation_state()

    def clear_form_confirm(self):
        """Pide confirmación y limpia los campos del formulario."""
        confirmar = askokcancel(
            title='Confirmar Limpieza',
            message='¿Estás seguro de que quieres limpiar todos los campos?',
            icon=WARNING)
        if confirmar:
            # Limpiar campos de entrada
            self.dni.delete(0, END)
            self.nombre.delete(0, END)
            self.apellido.delete(0, END)
            self.edad_var.set('20')
            self.genero_var.set('M')
            
            # Resetear colores y validaciones
            self.dni.configure({'bg': 'White'})
            # Nombre, Apellido y Edad no tienen color de validación que resetear
            self.validaciones = [0]
            self.check_validation_state()
            showinfo("Formulario Limpio", "Todos los campos han sido limpiados.")

    def create_client(self):
        """Crea el cliente con los 5 campos y los inserta en el Treeview."""
        dni_val = self.dni.get()
        nombre_val = self.nombre.get()
        apellido_val = self.apellido.get()
        edad_val = self.edad.get()
        genero_val = self.genero_var.get()
        datos = (dni_val, nombre_val, apellido_val, edad_val, genero_val)

        self.master.treeview.insert(
            parent='', index='end', iid=dni_val, 
            values=datos)
        
        db.Clientes.crear(dni_val, nombre_val, apellido_val, edad_val, genero_val)
        self.close()

    def close(self):
        self.destroy()
        self.update()

class EditClientWindow(Toplevel, CenterWidgetMixin):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Actualizar cliente")
        self.cliente_seleccionado = self.master.treeview.focus()
        self.campos = self.master.treeview.item(self.cliente_seleccionado, 'values')
        self.build()
        self.center()
        self.transient(parent) 
        self.grab_set() 

    def build(self):
        frame_inputs = Frame(self)
        frame_inputs.pack(padx=20, pady=10)

        Label(frame_inputs, text='DNI (no editable)').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        Label(frame_inputs, text='Nombre').grid(row=0, column=1, padx=5, pady=5, sticky='w')
        Label(frame_inputs, text='Apellido').grid(row=0, column=2, padx=5, pady=5, sticky='w')

        self.dni = Entry(frame_inputs)
        self.dni.grid(row=1, column=0, padx=5, pady=5)
        self.nombre = Entry(frame_inputs)
        self.nombre.grid(row=1, column=1, padx=5, pady=5)
        # Nombre no tiene validación, solo refresca el estado del botón
        self.nombre.bind('<KeyRelease>', lambda event: self.check_validation_state()) 
        self.apellido = Entry(frame_inputs)
        self.apellido.grid(row=1, column=2, padx=5, pady=5)
        # Apellido no tiene validación, solo refresca el estado del botón
        self.apellido.bind('<KeyRelease>', lambda event: self.check_validation_state())

        # Spinbox Edad
        edad_inicial = self.campos[3] if len(self.campos) > 3 else '20'
        Label(frame_inputs, text='Edad (20-100)').grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.edad_var = StringVar(value=edad_inicial)
        self.edad = Spinbox(frame_inputs, from_=20, to=100, textvariable=self.edad_var, wrap=True)
        self.edad.grid(row=3, column=0, padx=5, pady=5, sticky='ew')
        # Edad no tiene validación, solo refresca el estado del botón
        self.edad.bind('<KeyRelease>', lambda event: self.check_validation_state())
        self.edad.bind('<<Increment>>', lambda event: self.check_validation_state())
        self.edad.bind('<<Decrement>>', lambda event: self.check_validation_state())

        # Radiobutton Género
        genero_inicial = self.campos[4] if len(self.campos) > 4 else 'M'
        Label(frame_inputs, text='Género').grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky='w')
        frame_genero = Frame(frame_inputs)
        frame_genero.grid(row=3, column=1, columnspan=2, padx=5, pady=5, sticky='w')
        self.genero_var = StringVar(value=genero_inicial)
        
        Radiobutton(frame_genero, text='Masculino', variable=self.genero_var, value='M').pack(side=LEFT, padx=5)
        Radiobutton(frame_genero, text='Femenino', variable=self.genero_var, value='F').pack(side=LEFT, padx=5)
        Radiobutton(frame_genero, text='Otro', variable=self.genero_var, value='O').pack(side=LEFT, padx=5)


        # Llenar campos con datos
        self.dni.insert(0, self.campos[0])
        self.dni.configure(state=DISABLED, bg='lightgray')
        self.nombre.insert(0, self.campos[1])
        self.apellido.insert(0, self.campos[2])

        frame_buttons = Frame(self)
        frame_buttons.pack(pady=10)

        self.actualizar = Button(frame_buttons, text='Actualizar', command=self.edit_client)
        self.actualizar.grid(row=0, column=0, padx=5)
        Button(frame_buttons, text='Cancelar', command=self.close).grid(row=0, column=1, padx=5)

        # En la edición, asumimos que los datos existentes son válidos, por lo que el botón
        # de actualización siempre estará activo a menos que el DNI no sea válido (aunque es Disabled)
        self.actualizar.configure(state=NORMAL)

    def check_validation_state(self):
        """Solo actualiza el estado, pero como no hay validaciones, no hace nada funcional."""
        pass # No hay validaciones que chequear

    def edit_client(self):
        """Actualiza el cliente con los 5 campos."""
        dni_val = self.dni.get()
        nombre_val = self.nombre.get()
        apellido_val = self.apellido.get()
        edad_val = self.edad.get()
        genero_val = self.genero_var.get()
        
        datos = (dni_val, nombre_val, apellido_val, edad_val, genero_val)

        cliente = self.master.treeview.focus()
        self.master.treeview.item(cliente, values=datos)
        db.Clientes.modificar(dni_val, nombre_val, apellido_val, edad_val, genero_val)
        self.close()

    def close(self):
        self.destroy()
        self.update()

    def validate(self, event, index):
        """Solo se mantiene para compatibilidad, pero no tiene lógica de validación aquí."""
        pass 


class MainWindow(Tk, CenterWidgetMixin):
    """Clase para generar interfaz grafica"""
    def __init__(self):
        super().__init__()
        self.title("Gestor de clientes")
        self.build()
        self.center()

    def build(self):
        """Metodo para el Treeview (modificado para 5 columnas)"""
        frame = Frame(self)
        frame.pack()

        treeview = ttk.Treeview(frame)
        treeview['columns'] = ('DNI', 'Nombre', 'Apellido', 'Edad', 'Género')

        treeview.column('#0', width=0, stretch=NO)
        treeview.column('DNI', anchor=CENTER, width=100)
        treeview.column('Nombre', anchor=CENTER, width=150)
        treeview.column('Apellido', anchor=CENTER, width=150)
        treeview.column('Edad', anchor=CENTER, width=70) 
        treeview.column('Género', anchor=CENTER, width=70) 

        treeview.heading('DNI', text='DNI', anchor=CENTER)
        treeview.heading('Nombre', text='Nombre', anchor=CENTER)
        treeview.heading('Apellido', text='Apellido', anchor=CENTER)
        treeview.heading('Edad', text='Edad', anchor=CENTER)
        treeview.heading('Género', text='Género', anchor=CENTER)

        scrollbar = Scrollbar(frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        treeview['yscrollcommand'] = scrollbar.set

        for cliente in db.Clientes.lista:
            # Obtener los 5 campos si existen
            datos = (
                getattr(cliente, 'dni', ''), 
                getattr(cliente, 'nombre', ''), 
                getattr(cliente, 'apellido', ''), 
                getattr(cliente, 'edad', 'N/A'), 
                getattr(cliente, 'genero', 'N/A')
            )
            treeview.insert(
                parent='', index='end', iid=datos[0], 
                values=datos)

        treeview.pack()

        frame = Frame(self)
        frame.pack(pady=20)

        Button(frame, text='Crear', command=self.create).grid(column=0, row=0)
        Button(frame, text='Modificar', command=self.edit).grid(column=1, row=0)
        Button(frame, text='Borrar', command=self.delete).grid(column=2, row=0)

        self.treeview = treeview

    def create(self):
        CreateClientWindow(self)

    def edit(self):
        if self.treeview.focus():
            EditClientWindow(self)
        else:
            showinfo("Atención", "Debes seleccionar un cliente para modificar.")

    def delete(self):
        cliente = self.treeview.focus()
        if cliente:
            campos = self.treeview.item(cliente, 'values')
            nombre_completo = f'{campos[1]} {campos[2]}' if len(campos) > 1 else 'cliente'
            confirmar = askokcancel(
                title='Confirmar borrado',
                message=f'Borrar {nombre_completo}?',
                icon=WARNING)
            if confirmar:
                self.treeview.delete(cliente)
                db.Clientes.borrar(campos[0])
        else:
            showinfo("Atención", "Debes seleccionar un cliente para borrar.")
