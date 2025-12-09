from django.urls import path
from . import views

urlpatterns = [
    # Login y Logout
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Inicio
    path('inicio/', views.inicio, name='inicio'),
    
    # Productos (CRUD)
    path('productos/', views.listar_productos, name='listar'),
    path('productos/crear/', views.crear_producto, name='crear'),
    path('productos/editar/<int:id>/', views.editar_producto, name='editar'),
    path('productos/eliminar/<int:id>/', views.eliminar_producto, name='eliminar_producto'),

    # CATEGORÍAS
    path('categorias/', views.listar_categorias, name='listar_categorias'),
    path('categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('categorias/editar/<int:id_categoria>/', views.editar_categoria, name='editar_categoria'),

    # Usuarios
    path('usuarios/', views.listar_usuarios, name='listar_usuarios'),
    path('usuarios/crear/', views.crear_usuario, name='crear_usuario'),
    path('usuarios/eliminar/<int:id>/', views.eliminar_usuario, name='eliminar_usuario'),
    path('categorias/eliminar/<int:id>/', views.eliminar_categoria, name='eliminar_categoria'),

    # Panel de ventas
    path('ventas/', views.listar_ventas, name='listar_ventas'),
    path('ventas/<int:id>/', views.detalle_venta, name='detalle_venta'),
    path('ventas/detalle/eliminar/<int:detalle_id>/', views.eliminar_detalle_orden, name='eliminar_detalle'),
    path('ventas/eliminar/<int:id>/', views.eliminar_orden, name='eliminar_orden'),

]

