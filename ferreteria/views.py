from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q, ProtectedError
from django.contrib.auth.models import User
from django.contrib import messages

from tienda.models import Orden, DetalleOrden
from .forms import ProductoForm, CategoriaForm, RegistroUsuarioAdminForm 
from .models import Producto, Categoria

#Funciones de Ayuda y Login

def es_admin(user):
    return user.username == 'administrador' or user.is_superuser

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user) 
            if user.is_superuser or user.is_staff:
                return redirect('inicio') 
            else:
                return redirect('home')   
    else:
        form = AuthenticationForm()
    return render(request, 'ferreteria/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def inicio(request):
    return render(request, 'ferreteria/inicio.html')

#Vistas de PRODUCTOS

@login_required
@user_passes_test(es_admin)
def listar_productos(request):
    categorias = Categoria.objects.all()
    productos = Producto.objects.all()
    query = request.GET.get('q')
    if query:
        if query.isdigit():
            productos = Producto.objects.filter(Q(nombre__icontains=query) | Q(id=query))
        else:
            productos = Producto.objects.filter(nombre__icontains=query)
    
    categoria_id = request.GET.get("categoria")
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    oferta = request.GET.get("oferta")
    if oferta == "1":
        productos = productos.filter(oferta__gt=0)
    return render(request, 'ferreteria/listar.html', {'productos': productos, 'categorias':categorias})

@login_required
@user_passes_test(es_admin)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('listar')
    else:
        form = ProductoForm()
    return render(request, 'ferreteria/formulario.html', {'form': form, 'titulo': 'Agregar Producto'})

@login_required
@user_passes_test(es_admin)
def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('listar')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'ferreteria/formulario.html', {'form': form, 'titulo': 'Modificar Producto'})

@login_required
@user_passes_test(es_admin)
def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        try:
            producto.delete()
            messages.success(request, 'Producto eliminado con exito')
            return redirect('listar')
        except ProtectedError:
            messages.error(request, 'No se puede eliminar este producto porque ya ha sido utilizado en ventas')
            return redirect('listar')
    return render(request, 'ferreteria/eliminar.html', {'producto': producto})

#Vistas de CATEGORÍAS

@login_required
@user_passes_test(es_admin)
def listar_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'ferreteria/lista_categorias.html', {'categorias': categorias})

@login_required
@user_passes_test(es_admin)
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'ferreteria/form_categoria.html', {'form': form, 'titulo': 'Nueva Categoría'})

@login_required
@user_passes_test(es_admin)
def editar_categoria(request, id_categoria):
    categoria = get_object_or_404(Categoria, pk=id_categoria)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            return redirect('listar_categorias')
    else:
        form = CategoriaForm(instance=categoria)

    return render(request, 'ferreteria/form_categoria.html', {'form': form, 'titulo': 'Editar Categoría'})

#GESTIÓN DE USUARIOS

@login_required
@user_passes_test(es_admin)
def listar_usuarios(request):
    usuarios = User.objects.all()
    return render(request, 'ferreteria/listar_usuarios.html', {'usuarios': usuarios})

@login_required
@user_passes_test(es_admin)
def crear_usuario(request):
    if request.method == 'POST':
        form = RegistroUsuarioAdminForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_usuarios')
    else:
        form = RegistroUsuarioAdminForm()
    
    return render(request, 'ferreteria/crear_usuario.html', {'form': form, 'titulo': 'Registrar Nuevo Usuario'})

@login_required
@user_passes_test(es_admin)
def eliminar_usuario(request, id):
    usuario_a_eliminar = get_object_or_404(User, id=id)
    
    if usuario_a_eliminar == request.user:
        return redirect('listar_usuarios')

    if request.method == 'POST':
        usuario_a_eliminar.delete()
        return redirect('listar_usuarios')
    
    return render(request, 'ferreteria/eliminar_usuario.html', {'usuario': usuario_a_eliminar})


@login_required
@user_passes_test(es_admin)
def eliminar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    
    if request.method == 'POST':
        categoria.delete()
        return redirect('listar_categorias')
    
    return render(request, 'ferreteria/eliminar_categoria.html', {'categoria': categoria})

# Panel de ventas

@login_required
@user_passes_test(es_admin)
def listar_ventas(request):
    ventas = Orden.objects.select_related("usuario").order_by("-fecha")

    return render(request, "ferreteria/ventas_listado.html", {
        "ventas": ventas
    })

@login_required
@user_passes_test(es_admin)
def detalle_venta(request, id):
    orden = get_object_or_404(Orden, id=id)
    detalles = DetalleOrden.objects.filter(orden=orden).select_related("producto")

    return render(request, "ferreteria/venta_detalle.html", {
        "orden": orden,
        "detalles": detalles
    })

@login_required
def eliminar_detalle_orden(request, detalle_id):
    detalle = get_object_or_404(DetalleOrden, id=detalle_id)
    orden = detalle.orden

    subtotal = detalle.cantidad * detalle.precio_al_momento
    
    detalle.delete()

    nuevo_total = sum(
        d.cantidad * d.precio_al_momento 
        for d in DetalleOrden.objects.filter(orden=orden)
    )

    orden.total = nuevo_total
    orden.save()

    messages.success(request, "Producto eliminado del detalle correctamente.")

    if nuevo_total == 0:
        orden.delete()
        messages.success(request, "La orden quedó vacía y fue eliminada.")
        return redirect('listar_ventas')

    return redirect('detalle_venta', id=orden.id)


@login_required
def eliminar_orden(request, id):
    orden = get_object_or_404(Orden, id=id)

    DetalleOrden.objects.filter(orden=orden).delete()

    orden.delete()

    messages.success(request, "La orden completa ha sido eliminada correctamente.")

    return redirect('listar_ventas')
