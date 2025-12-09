from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('detalle/<int:id>/', views.detalle, name='detalle'),

    # Carrito
    path('agregar/<int:producto_id>/', views.agregar_producto, name='agregar'),
    path('eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar'),
    path('restar/<int:producto_id>/', views.restar_producto, name='restar'),
    path('limpiar/', views.limpiar_carrito, name='limpiar'),
    path('registro/', views.registro, name='registro'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),

    # Compra
    path('confirmar_compra/', views.confirmar_compra, name='confirmar_compra'),
    path('procesar_compra/', views.procesar_compra, name='procesar_compra'),
    path('compra_exitosa/', views.compra_exitosa, name='compra_exitosa'), 

    path('ofertas/', views.home, {'categoria_id': 'ofertas'}, name='ver_ofertas'),
    path('categoria/<int:categoria_id>/', views.home, name='filtrar_categoria'),
    path("nuevos/", views.home, {"categoria_id": "nuevos"}, name="ver_nuevos"),
    
    # Perfil
    path('mis-compras/', views.mis_compras, name='mis_compras'),
    path('mis-compras/<int:id>/', views.detalle_mi_compra, name='detalle_mi_compra'),
]