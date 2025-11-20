from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import Miembro, Asistencia

# Formulario para crear/editar miembros
from django import forms
from .models import Miembro

class MiembroForm(forms.ModelForm):
    class Meta:
        model = Miembro
        fields = [
            'nombre', 
            'apellido', 
            'rut', 
            'fecha_nacimiento', 
            'telefono', 
            'email', 
            'password'  
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'rut': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control'})  
        }



# Formulario para registrar asistencia
class AsistenciaForm(forms.ModelForm):
    miembro = forms.ModelChoiceField(
        queryset=Miembro.objects.all().order_by('apellido', 'nombre'),
        label="Seleccionar Miembro"
    )

    class Meta:
        model = Asistencia
        fields = ['miembro'] 

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['miembro'].widget.attrs.update({'class': 'form-select'})


# Formulario de Registro con estilos Bootstrap
class CustomUserCreationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

# Formulario de Login con estilos Bootstrap
class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password'].widget.attrs.update({'class': 'form-control'})