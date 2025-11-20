from django.contrib import admin
from .models import Miembro, Asistencia, Pago 

# Registra tus modelos aquí
admin.site.register(Miembro)
admin.site.register(Asistencia)
admin.site.register(Pago)