from django.db import models

# Create your models here.

class Laboratorio(models.Model):
    nombre = models.CharField(max_length=200, unique=True)
    direccion = models.CharField(max_length=300, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    contacto = models.CharField(max_length=200, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Laboratorio'
        verbose_name_plural = 'Laboratorios'
        ordering = ['nombre']

class Proveedor(models.Model):
    nombre = models.CharField(max_length=200, unique=True)
    rut = models.CharField(max_length=20, blank=True, null=True)
    direccion = models.CharField(max_length=300, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    contacto = models.CharField(max_length=200, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']

class Producto(models.Model):
    Nombre = models.CharField(max_length=200)
    Genérico = models.CharField(max_length=200)
    Laboratorio = models.CharField(max_length=200)
    Proveedor = models.CharField(max_length=200)
    Principio_Activo = models.CharField(max_length=200)
    Codigo_de_Barras = models.CharField(max_length=200, unique=True)
    Precio = models.DecimalField(max_digits=16, decimal_places=0)
    Stock = models.IntegerField()
    Stock_Critico = models.IntegerField()
    Perecedero = models.BooleanField(default=False)
    Fecha_de_Ingreso = models.DateField(null=True, blank=True)
    Fecha_de_Vencimiento = models.DateField(null=True, blank=True)
    Lote = models.CharField(max_length=200)
    Numero_de_factura = models.CharField(max_length=200)
    Fecha_de_factura = models.DateField(null=True, blank=True)
    Orden_de_compra = models.CharField(max_length=200)

    def __str__(self):
        return self.Nombre

    @property
    def stock_estado(self):
        if self.Stock <=0:
            return 'sin_stock'
        elif self.Stock <= self.Stock_Critico:
            return 'stock_critico'
        else:
            return 'stock_normal'
        
class EntradaStock(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='entradas')
    cantidad = models.IntegerField()
    fecha = models.DateField(auto_now_add=True)
    motivo = models.TextField(blank=True, null=True)
    proveedor = models.CharField(max_length=200, blank=True, null=True)
    numero_de_factura = models.CharField(max_length=200)
    orden_de_compra = models.CharField(max_length=200, blank=True, null=True)
    lote = models.CharField(max_length=200, blank=True, null=True)
    fecha_de_vencimiento = models.DateField(null=True, blank=True)
    fecha_de_ingreso = models.DateField(null=True, blank=True)
    precio_unitario = models.DecimalField(max_digits=16, decimal_places=0, default=0)
    precio_total = models.DecimalField(max_digits=16, decimal_places=0, default=0)

    def save(self, *args, **kwargs):
        if not self.precio_total:
            self.precio_total = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Entrada de Stock - Producto: {self.producto.Nombre} - Cantidad: {self.cantidad} - Fecha: {self.fecha}"

    class Meta:
        verbose_name = 'Entrada de Stock'
        verbose_name_plural = 'Entradas de Stock'
        ordering = ['-fecha']