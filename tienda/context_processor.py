from ferreteria.models import Categoria

def extras_globales(request):

    total = 0
    if request.user.is_authenticated:
        if "carrito" in request.session:
            for key, value in request.session["carrito"].items():
                total += int(value["precio"]) * value["cantidad"]
    
    categorias = Categoria.objects.all()

    return {
        "importe_total_carrito": total,
        "categorias_menu": categorias 
    }