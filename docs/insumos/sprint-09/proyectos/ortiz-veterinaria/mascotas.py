
class Mascota:
    def __init__(self, identificador, nombre, especie, edad, propietario):
        if not identificador or not identificador.strip():
            raise ValueError("El identificador es obligatorio.")

        if not nombre or not nombre.strip():
            raise ValueError("El nombre de la mascota es obligatorio.")

        if especie.lower() not in ("perro", "gato", "otro"):
            raise ValueError("La especie debe ser perro, gato u otro.")

        if edad < 0:
            raise ValueError("La edad no puede ser negativa.")

        if not propietario or not propietario.strip():
            raise ValueError("El propietario es obligatorio.")

        self.identificador = identificador
        self.nombre = nombre
        self.especie = especie.lower()
        self.edad = edad
        self.propietario = propietario

    def obtener_informacion(self):
        return {
            "identificador": self.identificador,
            "nombre": self.nombre,
            "especie": self.especie,
            "edad": self.edad,
            "propietario": self.propietario
        }


class RegistroMascotas:
    def __init__(self):
        self.mascotas = {}

    def registrar(self, mascota):
        if mascota.identificador in self.mascotas:
            raise ValueError("La mascota ya está registrada.")

        self.mascotas[mascota.identificador] = mascota
        return True

    def buscar(self, identificador):
        return self.mascotas.get(identificador)

    def listar(self):
        return list(self.mascotas.values())
