from django.urls import path
from django.shortcuts import redirect
from . import views


urlpatterns = [
    path('', lambda request: redirect('panel_principal')),
    path('panel/', views.panel_principal, name='panel_principal'),

    # Páginas principales
    path('pagos/', views.pagos, name='pagos'),
    path('asistencia/', views.asistencia, name='asistencia'),
    path('reportes/', views.reportes, name='reportes'),
    path('configuracion/', views.configuracion, name='configuracion'),

    # Miembros CRUD
    path('miembros/', views.miembros, name='miembros'),
    path('miembros/editar/<int:id>/', views.editar_miembro, name='editar_miembro'),
    path('miembros/eliminar/<int:id>/', views.eliminar_miembro, name='eliminar_miembro'),

    # Autenticación (solo el login sin validación de dígito verificador)
    path('login/', views.login_rut_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
