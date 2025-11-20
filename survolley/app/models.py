from django.db import models

class Equipo(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Miembro(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    rut = models.CharField(max_length=12, unique=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    telefono = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    password = models.CharField(max_length=128, blank=True, null=True)
    fecha_registro = models.DateField(auto_now_add=True)
    equipos = models.ManyToManyField(Equipo, blank=True)

    ROL_CHOICES = [
        ('miembro', 'Miembro'),
        ('jugador', 'Jugador'),
        ('entrenador', 'Entrenador'),
        ('coach', 'Coach'),
    ]
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='miembro')

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Asistencia(models.Model):
    miembro = models.ForeignKey(Miembro, on_delete=models.CASCADE)
    fecha = models.DateField(auto_now_add=True)
    presente = models.BooleanField(default=True)

    class Meta:
        unique_together = ('miembro', 'fecha')
        verbose_name_plural = "Asistencias"

    def __str__(self):
        return f"Asistencia de {self.miembro} el {self.fecha}"


class Pago(models.Model):
    miembro = models.ForeignKey(Miembro, on_delete=models.CASCADE)
    monto = models.DecimalField(max_digits=8, decimal_places=2)
    fecha_pago = models.DateField(auto_now_add=True)
    descripcion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Pago de {self.miembro} - ${self.monto} el {self.fecha_pago}"


class Configuracion(models.Model):
    nombre_club = models.CharField(max_length=100, default='SurVolley')
    moneda = models.CharField(max_length=10, default='CLP')
    color_principal = models.CharField(max_length=7, default='#0d9488')
    telefono_club = models.CharField(max_length=20, blank=True, null=True)
    correo_club = models.EmailField(blank=True, null=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Configuración de {self.nombre_club}"
