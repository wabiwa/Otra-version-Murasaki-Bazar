from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Producto, Categoria
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# 1. Formulario de Categoría
class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = '__all__'
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la categoría'}),
        }

# 2. Formulario de Producto (Con Pre-venta integrada)
class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = '__all__'
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Peluche Frieren'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Detalles del producto...'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),

            'oferta': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '99',
                'placeholder': 'Ej: 20 (significa 20% de descuento)'
            }),
            
            'fecha_ingreso': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            
            'imagen': forms.FileInput(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),

            'es_preventa': forms.CheckboxInput(attrs={'class': 'form-check-input', 'style': 'margin-left: 10px;'}),
            'fecha_llegada': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'class': 'form-control', 'type': 'date'} 
            ),
        }

    def clean_precio_unitario(self):
        precio = self.cleaned_data.get('precio_unitario')
        if precio is not None and precio <= 0:
            raise ValidationError("El precio debe ser mayor a 0.")
        return precio

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')
        if stock is not None and stock < 0:
            raise ValidationError("El stock no puede ser negativo.")
        return stock
    
    def clean_oferta(self):
        oferta = self.cleaned_data.get('oferta')
        if oferta < 0 or oferta > 99:
            raise ValidationError("La oferta debe estar entre 0% y 99%.")
        return oferta

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if len(nombre) < 3:
            raise ValidationError("El nombre del producto es muy corto.")
        if nombre.isnumeric():
            raise ValidationError("El nombre no puede ser solo números.")
        return nombre
    
    def clean(self):
        cleaned = super().clean()
        es_preventa = cleaned.get("es_preventa")
        fecha_llegada = cleaned.get("fecha_llegada")

        if es_preventa and not fecha_llegada:
            raise ValidationError("Debes ingresar una fecha de llegada para productos en pre-venta.")

        if not es_preventa:
            cleaned["fecha_llegada"] = None

        return cleaned

# 3. Formulario para Crear Usuarios (Staff/Admin)
class RegistroUsuarioAdminForm(UserCreationForm):
    # Agregamos campos extra para controlar permisos
    first_name = forms.CharField(max_length=30, required=True, label="Nombre")
    last_name = forms.CharField(max_length=30, required=True, label="Apellido")
    email = forms.EmailField(required=True, label="Correo Electrónico")
    es_staff = forms.BooleanField(required=False, label="¿Es Vendedor/Staff?", help_text="Marcar si quieres que este usuario pueda entrar al panel de administración.")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'es_staff']

    def save(self, commit=True):
        # Guardamos el usuario y actualizamos su permiso de staff
        user = super().save(commit=False)
        user.is_staff = self.cleaned_data['es_staff']
        if commit:
            user.save()
        return user