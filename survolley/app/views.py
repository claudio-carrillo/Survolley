from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from datetime import timedelta

from .models import Miembro, Asistencia, Pago

# =========================================================
# FUNCIÓN DE AUTENTICACIÓN PERSONALIZADA
# =========================================================

def autenticar(usuario, rol, pswrd):
    return usuario and hasattr(usuario, "tipo_usuario") and usuario.tipo_usuario and usuario.tipo_usuario.nombre == rol and check_password(pswrd, usuario.password)


# =========================================================
# MIEMBROS CRUD
# =========================================================

def miembros(request):
    query = request.GET.get('q')
    if query:
        miembros = Miembro.objects.filter(
            Q(nombre__icontains=query) |
            Q(apellido__icontains=query) |
            Q(rut__icontains=query)
        )
    else:
        miembros = Miembro.objects.all().order_by('id')

    # ================================================
    # CREAR MIEMBRO (POST)
    # ================================================
    if request.method == 'POST':
        Miembro.objects.create(
            nombre=request.POST.get('nombre'),
            apellido=request.POST.get('apellido'),
            rut=request.POST.get('rut'),
            fecha_nacimiento=request.POST.get('fecha_nacimiento') or None,
            telefono=request.POST.get('telefono'),
            email=request.POST.get('email'),
            password=make_password(request.POST.get('password')) if request.POST.get('password') else None,

            # ⭐ NUEVO CAMPO
            rol=request.POST.get('rol')
        )

        messages.success(request, '✅ Miembro agregado correctamente.')
        return redirect('miembros')

    return render(request, 'miembros.html', {'miembros': miembros})


def editar_miembro(request, id):
    miembro = get_object_or_404(Miembro, id=id)

    if request.method == 'POST':
        miembro.nombre = request.POST.get('nombre')
        miembro.apellido = request.POST.get('apellido')
        miembro.rut = request.POST.get('rut')
        miembro.fecha_nacimiento = request.POST.get('fecha_nacimiento') or None
        miembro.telefono = request.POST.get('telefono')
        miembro.email = request.POST.get('email')

        # ⭐ AGREGADO: actualizar rol
        miembro.rol = request.POST.get('rol')

        nueva_contra = request.POST.get('password')
        if nueva_contra:
            miembro.password = make_password(nueva_contra)

        miembro.save()
        messages.success(request, '✅ Miembro actualizado correctamente.')
        return redirect('miembros')

    return render(request, 'editar_miembro.html', {'miembro': miembro})


def eliminar_miembro(request, id):
    miembro = get_object_or_404(Miembro, id=id)
    miembro.delete()
    messages.info(request, '🗑️ Miembro eliminado correctamente.')
    return redirect('miembros')


# =========================================================
# PANEL PRINCIPAL
# =========================================================

def panel_principal(request):
    total_miembros = Miembro.objects.count()
    total_asistencias = Asistencia.objects.count()
    total_presentes = Asistencia.objects.filter(presente=True).count()

    porcentaje_asistencia = round((total_presentes / total_asistencias) * 100, 1) if total_asistencias > 0 else 0
    porcentaje_pagos = round((Pago.objects.count() / total_miembros) * 100, 1) if total_miembros > 0 else 0

    pagos = Pago.objects.select_related('miembro').order_by('-fecha_pago')[:5]

    contexto = {
        'total_miembros': total_miembros,
        'porcentaje_asistencia': porcentaje_asistencia,
        'porcentaje_pagos': porcentaje_pagos,
        'pagos': pagos,
    }

    return render(request, 'panel_principal.html', contexto)


# =========================================================
# PAGOS
# =========================================================

def pagos(request):
    miembros = Miembro.objects.all().order_by('apellido')

    if request.method == 'POST':
        miembro_id = request.POST.get('miembro')
        monto = request.POST.get('monto')
        fecha_pago = request.POST.get('fecha_pago') or timezone.now().date()
        descripcion = request.POST.get('descripcion', '')

        if miembro_id and monto:
            Pago.objects.create(
                miembro_id=miembro_id,
                monto=monto,
                fecha_pago=fecha_pago,
                descripcion=descripcion
            )
            messages.success(request, '✅ Pago registrado correctamente.')
            return redirect('pagos')
        else:
            messages.error(request, '⚠️ Debes completar todos los campos obligatorios.')

    pagos = Pago.objects.select_related('miembro').order_by('-fecha_pago')

    contexto = {
        'miembros': miembros,
        'pagos': pagos,
    }

    return render(request, 'pagos.html', contexto)


# =========================================================
# ASISTENCIA
# =========================================================

def asistencia(request):
    miembros = Miembro.objects.all().order_by('id')
    fecha = timezone.now().date()

    if request.method == 'POST':
        fecha = request.POST.get('fecha') or timezone.now().date()
        presentes = request.POST.getlist('presentes')

        for miembro in miembros:
            presente = str(miembro.id) in presentes
            Asistencia.objects.update_or_create(
                miembro=miembro,
                fecha=fecha,
                defaults={'presente': presente}
            )

        messages.success(request, "✅ Asistencia guardada correctamente.")
        return redirect('asistencia')

    registros = Asistencia.objects.order_by('-fecha')
    return render(request, 'asistencia.html', {'miembros': miembros, 'registros': registros, 'fecha': fecha})


# =========================================================
# REPORTES
# =========================================================

def reportes(request):
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    tipo = request.GET.get('tipo', 'general')

    filtros_fecha = {}
    if fecha_inicio:
        filtros_fecha['fecha__gte'] = fecha_inicio
    if fecha_fin:
        filtros_fecha['fecha__lte'] = fecha_fin

    registros = []
    resumen = {}

    if tipo in ['asistencia', 'general']:
        asistencias = Asistencia.objects.filter(**filtros_fecha).select_related('miembro')
        resumen['asistencias_totales'] = asistencias.count()
        resumen['asistencias_presentes'] = asistencias.filter(presente=True).count()

        for a in asistencias:
            registros.append({
                'miembro': f"{a.miembro.nombre} {a.miembro.apellido}",
                'fecha': a.fecha,
                'asistencia': a.presente,
                'pago_realizado': None,
                'monto': None
            })

    if tipo in ['pagos', 'general']:
        pagos = Pago.objects.select_related('miembro')
        if fecha_inicio:
            pagos = pagos.filter(fecha_pago__gte=fecha_inicio)
        if fecha_fin:
            pagos = pagos.filter(fecha_pago__lte=fecha_fin)

        resumen['pagos_totales'] = pagos.count()
        resumen['monto_total'] = pagos.aggregate(Sum('monto'))['monto__sum'] or 0

        for p in pagos:
            registros.append({
                'miembro': f"{p.miembro.nombre} {p.miembro.apellido}",
                'fecha': p.fecha_pago,
                'asistencia': None,
                'pago_realizado': True,
                'monto': p.monto
            })

    if tipo in ['miembros', 'general']:
        miembros = Miembro.objects.all()
        for m in miembros:
            registros.append({
                'miembro': f"{m.nombre} {m.apellido}",
                'fecha': m.fecha_nacimiento or "",
                'asistencia': None,
                'pago_realizado': None,
                'monto': None
            })

    contexto = {
        'registros': registros,
        'resumen': resumen,
        'tipo': tipo,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin
    }

    return render(request, 'reportes.html', contexto)


# =========================================================
# CONFIGURACIÓN
# =========================================================

def configuracion(request):
    if request.method == 'POST':
        nombre_club = request.POST.get('nombre_club')
        moneda = request.POST.get('moneda')
        color_principal = request.POST.get('color_principal')
        telefono = request.POST.get('telefono')
        correo = request.POST.get('correo')

        messages.success(request, '✅ Configuración guardada correctamente.')
        return redirect('configuracion')

    return render(request, 'configuracion.html')


# =========================================================
# REGISTRO
# =========================================================

from django.contrib.auth import login
from .forms import MiembroForm
from django.contrib.auth.hashers import make_password

def register_view(request):
    if request.method == 'POST':
        form = MiembroForm(request.POST)
        
        if form.is_valid():
            miembro = form.save(commit=False)
            miembro.password = make_password(form.cleaned_data['password'])
            miembro.save()

            login(request, miembro)
            messages.success(request, '¡Registro exitoso!')
            return redirect('panel_principal')
        else:
            messages.error(request, 'Error en el registro.')
    else:
        form = MiembroForm()

    return render(request, 'register.html', {'form': form})


# =========================================================
# LOGIN
# =========================================================

def login_view(request):
    if request.method == 'POST':
        rut = request.POST.get('username')
        password = request.POST.get('password')

        try:
            miembro = Miembro.objects.get(rut=rut)
            if miembro.password == password:
                request.session['miembro_id'] = miembro.id
                messages.success(request, f'✅ Bienvenido {miembro.nombre}')
                return redirect('panel_principal')
            else:
                messages.error(request, '⚠️ Contraseña incorrecta.')
        except Miembro.DoesNotExist:
            messages.error(request, '⚠️ RUT no encontrado.')

    return render(request, 'login.html', {'now': timezone.now()})


# =========================================================
# LOGIN POR RUT
# =========================================================

def login_rut_view(request):
    if request.method == 'POST':
        rut = request.POST.get('rut')
        password = request.POST.get('password')

        try:
            miembro = Miembro.objects.get(rut__iexact=rut)
        except Miembro.DoesNotExist:
            messages.error(request, '⚠️ RUT no encontrado.')
            return redirect('login')

        if miembro.password and check_password(password, miembro.password): 
            messages.success(request, f'✅ Bienvenido {miembro.nombre} {miembro.apellido}')
            return redirect('panel_principal')
        else:
            messages.error(request, '⚠️ Usuario o contraseña incorrectos.')
            return redirect('login')

    return render(request, 'login.html', {'now': timezone.now()})


def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('login')
