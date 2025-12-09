from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login 
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from ferreteria.models import Producto, Categoria
from .carrito import Carrito
from .forms import RegistroClienteForm 
from .models import Cliente, Orden, DetalleOrden 
from datetime import timedelta

def detalle(request, id):
    producto = get_object_or_404(Producto, id=id)
    return render(request, 'tienda/detalle.html', {'producto': producto})

def ver_carrito(request):
    return render(request, 'tienda/carrito.html')

def registro(request):
    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            Cliente.objects.create(
                user=user,
                telefono=form.cleaned_data['telefono'],
                direccion=form.cleaned_data['direccion']
            )

            login(request, user)
            return redirect('home')
    else:
        form = RegistroClienteForm()

    return render(request, 'tienda/registro.html', {'form': form})


def agregar_producto(request, producto_id):
    carrito = Carrito(request)
    producto = get_object_or_404(Producto, id=producto_id)
    carrito.agregar(producto=producto)
    return redirect(request.META.get('HTTP_REFERER', 'home'))

def eliminar_producto(request, producto_id):
    carrito = Carrito(request)
    producto = get_object_or_404(Producto, id=producto_id)
    carrito.eliminar(producto=producto)
    return redirect(request.META.get('HTTP_REFERER', 'home'))

def restar_producto(request, producto_id):
    carrito = Carrito(request)
    producto = get_object_or_404(Producto, id=producto_id)
    carrito.restar(producto=producto)
    return redirect(request.META.get('HTTP_REFERER', 'home'))

def limpiar_carrito(request):
    carrito = Carrito(request)
    carrito.limpiar()
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required 
def procesar_compra(request):
    carrito = Carrito(request)
    
    if not carrito.carrito:
        return redirect('home')

    total_compra = sum(
        int(item["precio"]) * int(item["cantidad"])
        for item in carrito.carrito.values()
    )

    nueva_orden = Orden.objects.create(
        usuario=request.user,
        total=total_compra
    )

    for item in carrito.carrito.values():
        producto = Producto.objects.get(id=item["producto_id"])
        
        DetalleOrden.objects.create(
            orden=nueva_orden,
            producto=producto,
            cantidad=item["cantidad"],
            precio_al_momento=int(item["precio"])
        )

        if not producto.es_preventa:
            producto.stock = producto.stock - item["cantidad"]
            producto.save()

    carrito.limpiar()
    
    return redirect('compra_exitosa') 

@login_required 
def compra_exitosa(request):
    return render(request, 'tienda/compra_exitosa.html')

@login_required
def confirmar_compra(request):
    carrito = request.session.get("carrito", {})

    # Preparamos la lista de productos con subtotales
    productos = []
    total = 0

    for item in carrito.values():
        subtotal = int(item["precio"]) * int(item["cantidad"])
        total += subtotal

        productos.append({
            "nombre": item["nombre"],
            "imagen": item["imagen"],
            "precio": int(item["precio"]),
            "cantidad": int(item["cantidad"]),
            "subtotal": subtotal,
        })

    return render(request, "tienda/confirmar.html", {
        "productos": productos,
        "importe_total_carrito": total
    })

def home(request, categoria_id=None):
    categorias = Categoria.objects.all() 
    ofertas = Producto.objects.filter(oferta__gt=0)

    if categoria_id == "ofertas":
        productos = Producto.objects.filter(oferta__gt=0)

    elif categoria_id == "nuevos":
        hace_7_dias = (timezone.now() - timedelta(days=7)).date()
        productos = Producto.objects.filter(
            fecha_ingreso__gte=hace_7_dias,
            fecha_ingreso__lte=timezone.now().date()
)

    elif categoria_id:
        productos = Producto.objects.filter(categoria_id=categoria_id)
    else:
        productos = Producto.objects.all()   
    
    return render(request, 'tienda/home.html', {'productos': productos, 'bandera': True, 'ofertas':ofertas, 'categorias':categorias})

def base_tienda(request):
    categorias = Categoria.objects.all()
    return render(request, 'tienda/base.html', { 'categorias':categorias})

@login_required
def mis_compras(request):
    usuario = request.user
    cliente = Cliente.objects.filter(user=usuario).first()

    compras = Orden.objects.filter(usuario=usuario).order_by('-fecha')

    return render(request, 'tienda/mis_compras.html', {
        'usuario': usuario,
        'cliente': cliente,
        'compras': compras
    })

@login_required
def detalle_mi_compra(request, id):
    orden = get_object_or_404(Orden, id=id, usuario=request.user)
    detalles = DetalleOrden.objects.filter(orden=orden)

    return render(request, 'tienda/mis_compras_detalle.html', {
        'orden': orden,
        'detalles': detalles
    })
