from django.db import models
from django.core.exceptions import ValidationError 

class Categoria(models.Model):
    nombre = models.CharField(max_length=50, unique=True) 

    def clean(self):
        nombre_limpio = self.nombre.strip()
        if Categoria.objects.filter(nombre__iexact=nombre_limpio).exclude(pk=self.pk).exists():
            raise ValidationError(f'La categoría "{nombre_limpio}" ya existe. Por favor elige otro nombre.')

    def save(self, *args, **kwargs):
        self.clean()
        self.nombre = self.nombre.title()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    stock = models.IntegerField()
    precio_unitario = models.IntegerField()
    fecha_ingreso = models.DateField()
    imagen = models.ImageField(upload_to='productos/', verbose_name="Imagen del Producto")
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    oferta = models.IntegerField(default=0)
    es_preventa = models.BooleanField(default=False, verbose_name="¿Es Pre-venta?")
    fecha_llegada = models.DateField(null=True, blank=True, verbose_name="Fecha de Llegada")

    def precio_con_oferta(self):
        if self.oferta > 0:
            return int(self.precio_unitario * (100 - self.oferta) / 100)
        return self.precio_unitario
    
    def __str__(self):
        return self.nombre