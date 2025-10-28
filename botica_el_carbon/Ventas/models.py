from django.db import models
from django.contrib.auth import get_user_model
from Usuarios.models import Cliente
from Inventario.models import Producto

# Create your models here.

User = get_user_model()

class Venta(models.Model):
    ESTADO_CHOICES = [ 
        ('completada', 'Completada'),
        ('pendiente', 'Pendiente'),
        ('cancelada', 'Cancelada'),
    ]

    # agregar FORMA_PAGO_CHOICES si es necesario
    # FORMA_PAGO_CHOICES = [
    #     ('efectivo', 'Efectivo'),
    #     ('tarjeta', 'Tarjeta'),
    # ]

    # PODRIAMOS AGREGAR EL CAMPO FORMA DE PAGO, DINERO ENTREGADO Y VUELTO
    # forma_pago = models.CharField(max_length=20, choices=FORMA_PAGO_CHOICES, default='efectivo')
    # monto_entregado = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    # vuelto = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='compras')
    vendedor = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=16, decimal_places=0)
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='completada')
    notas = models.TextField(blank=True, null=True)
    productos = models.ManyToManyField(Producto, through='DetalleVenta')
    numero_de_factura = models.CharField(max_length=200, unique=True)
    fecha_de_factura = models.DateField(null=True, blank=True)
    orden_de_compra = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"Venta #{self.id} - Cliente: {self.cliente.nombre} {self.cliente.apellido} - Total: {self.total}"
    class Meta:
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha']

class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=16, decimal_places=0)
    subtotal = models.DecimalField(max_digits=16, decimal_places=0)

    def __str__(self):
        return f"Detalle de Venta #{self.venta.id} - Producto: {self.producto.Nombre} - Cantidad: {self.cantidad}"
    
    class Meta:
        verbose_name = 'Detalle de Venta'
        verbose_name_plural = 'Detalles de Ventas'
        ordering = ['venta', 'producto']

class LogVenta(models.Model):
    ACCION_CHOICES = [
        ('creacion', 'Creación'),
        ('cancelacion', 'Cancelación'),
        ('modificacion', 'Modificación'),
    ]
    
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='logs')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    accion = models.CharField(max_length=20, choices=ACCION_CHOICES)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    datos_adicionales = models.JSONField(default=dict, blank=True)
    
    def __str__(self):
        return f"Log {self.get_accion_display()} - Venta #{self.venta.id}"
    
    class Meta:
        verbose_name = 'Log de Venta'
        verbose_name_plural = 'Logs de Ventas'
        ordering = ['-fecha']