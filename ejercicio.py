import os
import tkinter as tk
from tkinter import ttk, messagebox


class Contacto:

    SEPARADOR = "!"

    def __init__(self, nombre: str, numero: int):
        self.nombre = nombre.strip()
        self.numero = int(numero)

    def a_linea_txt(self) -> str:
        return f"{self.nombre}{self.SEPARADOR}{self.numero}\n"

    @classmethod
    def desde_linea_txt(cls, linea: str) -> "Contacto":
        linea_limpia = linea.strip()
        partes = linea_limpia.split(cls.SEPARADOR)
        if len(partes) != 2:
            raise ValueError(f"Formato invalido en linea: '{linea_limpia}'")
        nombre, numero_str = partes[0].strip(), partes[1].strip()
        return cls(nombre=nombre, numero=int(numero_str))

    def __str__(self) -> str:
        return f"{self.nombre} - {self.numero}"


class GestorContactosTXT:

    def __init__(self, ruta_archivo: str = "friendsContact.txt"):
        self.ruta_archivo = ruta_archivo
        self._asegurar_archivo()

    def _asegurar_archivo(self) -> None:
        if not os.path.exists(self.ruta_archivo):
            with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
                pass

    def _cargar_todos(self) -> list[Contacto]:
        self._asegurar_archivo()
        contactos = []
        with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.strip():
                    contactos.append(Contacto.desde_linea_txt(linea))
        return contactos

    def _guardar_todos(self, contactos: list[Contacto]) -> None:
        with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
            for contacto in contactos:
                archivo.write(contacto.a_linea_txt())

    def crear_contacto(self, nuevo_contacto: Contacto) -> None:
        contactos = self._cargar_todos()
        for c in contactos:
            if c.nombre.lower() == nuevo_contacto.nombre.lower() or c.numero == nuevo_contacto.numero:
                raise ValueError(
                    f"El contacto '{nuevo_contacto.nombre}' o el numero '{nuevo_contacto.numero}' ya existe."
                )

        with open(self.ruta_archivo, "a", encoding="utf-8") as archivo:
            archivo.write(nuevo_contacto.a_linea_txt())

    def leer_contactos(self, filtro_nombre: str = "", filtro_numero: str = "") -> list[Contacto]:
        contactos = self._cargar_todos()
        nombre_q = filtro_nombre.strip().lower()
        numero_q = filtro_numero.strip()

        if not nombre_q and not numero_q:
            return contactos

        resultados = []
        for c in contactos:
            coincide_nombre = bool(nombre_q and nombre_q in c.nombre.lower())
            coincide_numero = bool(numero_q and numero_q in str(c.numero))
            if coincide_nombre or coincide_numero:
                resultados.append(c)
        return resultados

    def actualizar_contacto(self, nombre_buscar: str, nuevo_nombre: str, nuevo_numero: int) -> None:
        contactos = self._cargar_todos()
        nombre_objetivo = nombre_buscar.strip().lower()
        nuevo_nombre_limpio = nuevo_nombre.strip()
        nuevo_nombre_lower = nuevo_nombre_limpio.lower()
        nuevo_numero_int = int(nuevo_numero)
        encontrado = False

        for c in contactos:
            es_mismo_registro = c.nombre.lower() == nombre_objetivo
            if not es_mismo_registro:
                if c.nombre.lower() == nuevo_nombre_lower:
                    raise ValueError(f"El nombre '{nuevo_nombre_limpio}' ya pertenece a otro contacto.")
                if c.numero == nuevo_numero_int:
                    raise ValueError(f"El numero '{nuevo_numero_int}' ya esta asignado a otro contacto.")

        for c in contactos:
            if c.nombre.lower() == nombre_objetivo:
                c.nombre = nuevo_nombre_limpio
                c.numero = nuevo_numero_int
                encontrado = True
                break

        if not encontrado:
            raise LookupError(f"No se encontro ningun contacto con el nombre '{nombre_buscar}'.")

        self._guardar_todos(contactos)

    def eliminar_contacto(self, nombre_eliminar: str) -> None:
        contactos = self._cargar_todos()
        nombre_objetivo = nombre_eliminar.strip().lower()
        nuevos_contactos = [c for c in contactos if c.nombre.lower() != nombre_objetivo]

        if len(nuevos_contactos) == len(contactos):
            raise LookupError(f"No se encontro ningun contacto con el nombre '{nombre_eliminar}'.")

        self._guardar_todos(nuevos_contactos)


class AppCRUD(tk.Tk):

    def __init__(self, gestor: GestorContactosTXT):
        super().__init__()
        self.gestor = gestor
        self.nombre_seleccionado: str | None = None

        self.title("Gestion de Contactos - CRUD Archivos de Texto (POO)")
        self.geometry("620x460")
        self.resizable(False, False)
        self.configure(padx=20, pady=20)

        self._construir_interfaz()
        self._refrescar_tabla()

    def _construir_interfaz(self) -> None:
        lbl_titulo = ttk.Label(
            self,
            text="Agenda de Contactos (friendsContact.txt)",
            font=("Segoe UI", 14, "bold"),
        )
        lbl_titulo.pack(pady=(0, 15))

        frame_form = ttk.LabelFrame(self, text="Datos del Contacto", padding=15)
        frame_form.pack(fill="x", pady=(0, 15))

        ttk.Label(frame_form, text="Nombre:").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        self.entry_nombre = ttk.Entry(frame_form, width=38)
        self.entry_nombre.grid(row=0, column=1, sticky="w", pady=5)

        ttk.Label(frame_form, text="Numero:").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        self.entry_numero = ttk.Entry(frame_form, width=38)
        self.entry_numero.grid(row=1, column=1, sticky="w", pady=5)

        btn_limpiar = ttk.Button(frame_form, text="Limpiar campos", command=self._limpiar_campos)
        btn_limpiar.grid(row=0, column=2, rowspan=2, padx=(20, 0), sticky="ns")

        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill="x", pady=(0, 15))

        btn_create = ttk.Button(frame_botones, text="Create", width=15, command=self._accion_create)
        btn_create.pack(side="left", expand=True, padx=4)

        btn_read = ttk.Button(frame_botones, text="Read", width=15, command=self._accion_read)
        btn_read.pack(side="left", expand=True, padx=4)

        btn_update = ttk.Button(frame_botones, text="Update", width=15, command=self._accion_update)
        btn_update.pack(side="left", expand=True, padx=4)

        btn_delete = ttk.Button(frame_botones, text="Delete", width=15, command=self._accion_delete)
        btn_delete.pack(side="left", expand=True, padx=4)

        frame_tabla = ttk.LabelFrame(self, text="Registros en archivo", padding=10)
        frame_tabla.pack(fill="both", expand=True)

        columnas = ("nombre", "numero")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=8)
        self.tabla.heading("nombre", text="Nombre del Contacto")
        self.tabla.heading("numero", text="Numero Telefónico")
        self.tabla.column("nombre", width=290, anchor="w")
        self.tabla.column("numero", width=220, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)

    def _limpiar_campos(self) -> None:
        self.entry_nombre.delete(0, tk.END)
        self.entry_numero.delete(0, tk.END)
        self.nombre_seleccionado = None
        self.tabla.selection_remove(self.tabla.selection())

    def _al_seleccionar_fila(self, _event) -> None:
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0], "values")
            self.nombre_seleccionado = str(valores[0])
            self.entry_nombre.delete(0, tk.END)
            self.entry_nombre.insert(0, valores[0])
            self.entry_numero.delete(0, tk.END)
            self.entry_numero.insert(0, valores[1])

    def _refrescar_tabla(self, lista_contactos: list[Contacto] | None = None) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        contactos = lista_contactos if lista_contactos is not None else self.gestor.leer_contactos()
        for c in contactos:
            self.tabla.insert("", tk.END, values=(c.nombre, c.numero))

    def _validar_numero(self, texto_numero: str) -> int:
        limpio = texto_numero.strip()
        if not limpio:
            raise ValueError("El campo 'Numero' no puede estar vacio.")
        if not limpio.isdigit():
            raise ValueError("El numero telefonico debe contener unicamente digitos numericos.")
        return int(limpio)

    def _accion_create(self) -> None:
        try:
            nombre = self.entry_nombre.get().strip()
            if not nombre:
                raise ValueError("El campo 'Nombre' no puede estar vacio.")
            if Contacto.SEPARADOR in nombre:
                raise ValueError(f"El nombre no puede contener el caracter '{Contacto.SEPARADOR}'.")

            numero = self._validar_numero(self.entry_numero.get())
            contacto = Contacto(nombre=nombre, numero=numero)

            self.gestor.crear_contacto(contacto)
            self._refrescar_tabla()
            self._limpiar_campos()
            messagebox.showinfo("Exito (Create)", f"Contacto '{contacto.nombre}' agregado correctamente.")
        except ValueError as err:
            messagebox.showwarning("Validacion", str(err))
        except OSError as err:
            messagebox.showerror("Error de Archivo", f"No se pudo escribir en el archivo:\n{err}")

    def _accion_read(self) -> None:
        try:
            filtro_nombre = self.entry_nombre.get().strip()
            filtro_numero = self.entry_numero.get().strip()
            resultados = self.gestor.leer_contactos(
                filtro_nombre=filtro_nombre,
                filtro_numero=filtro_numero,
            )
            self._refrescar_tabla(resultados)

            criterio_mostrado = " / ".join(p for p in (filtro_nombre, filtro_numero) if p)
            if criterio_mostrado and not resultados:
                messagebox.showinfo("Consulta (Read)", f"No se encontraron contactos con '{criterio_mostrado}'.")
            elif criterio_mostrado:
                messagebox.showinfo("Consulta (Read)", f"Se encontraron {len(resultados)} coincidencia(s).")
        except (ValueError, OSError) as err:
            messagebox.showerror("Error de Lectura", str(err))

    def _accion_update(self) -> None:
        try:
            nuevo_nombre = self.entry_nombre.get().strip()
            if not nuevo_nombre:
                raise ValueError("El campo 'Nombre' no puede estar vacio para actualizar.")
            if Contacto.SEPARADOR in nuevo_nombre:
                raise ValueError(f"El nombre no puede contener el caracter '{Contacto.SEPARADOR}'.")

            nombre_buscar = self.nombre_seleccionado if self.nombre_seleccionado else nuevo_nombre
            nuevo_numero = self._validar_numero(self.entry_numero.get())

            self.gestor.actualizar_contacto(
                nombre_buscar=nombre_buscar,
                nuevo_nombre=nuevo_nombre,
                nuevo_numero=nuevo_numero,
            )

            self._refrescar_tabla()
            self._limpiar_campos()
            messagebox.showinfo("Exito (Update)", f"Contacto '{nuevo_nombre}' actualizado correctamente.")
        except (ValueError, LookupError) as err:
            messagebox.showwarning("Actualización", str(err))
        except OSError as err:
            messagebox.showerror("Error de Archivo", f"No se pudo actualizar el archivo:\n{err}")

    def _accion_delete(self) -> None:
        try:
            nombre = (self.nombre_seleccionado or self.entry_nombre.get()).strip()
            if not nombre:
                raise ValueError("Ingresa o selecciona el 'Nombre' del contacto que deseas eliminar.")

            confirmar = messagebox.askyesno(
                "Confirmar eliminacion", f"¿Seguro que deseas eliminar a '{nombre}'?"
            )
            if not confirmar:
                return

            self.gestor.eliminar_contacto(nombre_eliminar=nombre)
            self._refrescar_tabla()
            self._limpiar_campos()
            messagebox.showinfo("Exito (Delete)", f"Contacto '{nombre}' eliminado correctamente.")
        except (ValueError, LookupError) as err:
            messagebox.showwarning("Eliminacion", str(err))
        except OSError as err:
            messagebox.showerror("Error de Archivo", f"No se pudo modificar el archivo:\n{err}")


if __name__ == "__main__":
    gestor_txt = GestorContactosTXT("friendsContact.txt")
    app = AppCRUD(gestor=gestor_txt)
    app.mainloop()