document.addEventListener('DOMContentLoaded', function() {
    let carrito = [];
    let productos = [];

    // Cargar productos iniciales al enfocar el buscador
    document.getElementById('buscador').addEventListener('focus', function() {
        if (this.value === '') {
            buscarProductos('');
        }
    });

    // Función para buscar productos
    function buscarProductos(term) {
        fetch(`/ventas/buscar-productos-ajax/?term=${encodeURIComponent(term)}`)
            .then(response => response.json())
            .then(data => {
                productos = data;
                mostrarSugerencias(data);
            })
            .catch(error => {
                console.error('Error:', error);
            });
    }

    // Función para mostrar sugerencias
    function mostrarSugerencias(productos) {
        const menu = document.getElementById('sugerencias');
        menu.innerHTML = '';
        
        if (productos.length === 0) {
            menu.classList.add('hidden');
            return;
        }

        menu.classList.remove('hidden');
        productos.forEach(producto => {
            const li = document.createElement('li');
            li.className = "px-4 py-3 hover:bg-blue-100 cursor-pointer border-b";
            li.innerHTML = `
                <div class="flex justify-between items-center">
                    <div>
                        <div class="font-medium text-gray-900">${producto.nombre}</div>
                        <div class="text-sm text-gray-500">${producto.codigo} | ${producto.laboratorio}</div>
                    </div>
                    <div class="text-right">
                        <div class="font-semibold text-green-600">$${producto.precio.toLocaleString('es-CL')}</div>
                        <div class="text-xs text-gray-500">Stock: ${producto.stock}</div>
                    </div>
                </div>
            `;
            li.onclick = () => {
                document.getElementById('nombre_producto').value = producto.nombre;
                document.getElementById('nombre_producto').dataset.productId = producto.id;
                document.getElementById('nombre_producto').dataset.precio = producto.precio;
                document.getElementById('nombre_producto').dataset.stock = producto.stock;
                document.getElementById('cantidad').focus();
                menu.classList.add('hidden');
                
                // Mostrar información del producto seleccionado
                mostrarInfoProducto(producto);
            };
            menu.appendChild(li);
        });
    }

    // Función para mostrar información del producto
    function mostrarInfoProducto(producto) {
        const infoDiv = document.getElementById('info_producto');
        if (infoDiv) {
            infoDiv.innerHTML = `
                <div class="bg-blue-50 border border-blue-200 rounded p-3 mt-2">
                    <div class="text-sm">
                        <span class="font-medium">Stock disponible:</span> 
                        <span class="text-blue-600 font-semibold">${producto.stock} unidades</span>
                    </div>
                    <div class="text-sm">
                        <span class="font-medium">Precio:</span> 
                        <span class="text-green-600 font-semibold">$${producto.precio.toLocaleString('es-CL')}</span>
                    </div>
                </div>
            `;
        }
    }

    // Autocompletado de productos
    document.getElementById('buscador').addEventListener('input', function() {
        const query = this.value.trim();
        if (query.length >= 2) {
            buscarProductos(query);
        } else if (query === '') {
            buscarProductos(''); // Mostrar productos recientes
        } else {
            document.getElementById('sugerencias').classList.add('hidden');
        }
    });

    function actualizarCarrito() {
        const lista = document.getElementById('carrito-lista');
        lista.innerHTML = '';
        let subtotal = 0;
        
        if (carrito.length === 0) {
            lista.innerHTML = '<li class="text-gray-500 text-center py-4">No hay productos en el carrito</li>';
        } else {
            carrito.forEach((item, index) => {
                subtotal += item.precio * item.cantidad;
                const li = document.createElement('li');
                li.className = "flex justify-between items-center border-b pb-2 bg-gray-50 p-3 rounded";
                li.innerHTML = `
                    <div>
                        <div class="font-medium text-gray-900">${item.nombre}</div>
                        <div class="text-sm text-gray-500">$${item.precio.toLocaleString('es-CL')} c/u</div>
                    </div>
                    <div class="flex items-center space-x-2">
                        <button onclick="cambiarCantidad(${index}, -1)" class="bg-red-500 text-white px-2 py-1 rounded text-xs">-</button>
                        <span class="bg-white px-2 py-1 rounded text-sm font-medium">${item.cantidad}</span>
                        <button onclick="cambiarCantidad(${index}, 1)" class="bg-green-500 text-white px-2 py-1 rounded text-xs">+</button>
                        <button onclick="eliminarDelCarrito(${index})" class="bg-red-600 text-white px-2 py-1 rounded text-xs ml-2">×</button>
                    </div>
                    <div class="font-semibold text-green-600">$${(item.precio * item.cantidad).toLocaleString('es-CL')}</div>
                `;
                lista.appendChild(li);
            });
        }
        
        document.getElementById('subtotal').textContent = `$ ${subtotal.toLocaleString('es-CL')}`;
        let iva = subtotal * 0.19;
        document.getElementById('iva').textContent = `$ ${iva.toLocaleString('es-CL')}`;
        let total = subtotal + iva;
        document.getElementById('total').textContent = `$ ${total.toLocaleString('es-CL')}`;
        
        // Limpia vuelto si se vacía el carrito
        if (carrito.length === 0) {
            document.getElementById('monto_entregado').value = '';
            document.getElementById('vuelto').textContent = '$ 0';
        }
    }

    // Función global para cambiar cantidad
    window.cambiarCantidad = function(index, cambio) {
        const item = carrito[index];
        const nuevaCantidad = item.cantidad + cambio;
        
        if (nuevaCantidad <= 0) {
            carrito.splice(index, 1);
        } else {
            const stockDisponible = parseInt(document.querySelector(`[data-product-id="${item.id}"]`)?.dataset.stock) || item.stockOriginal || 999;
            if (nuevaCantidad <= stockDisponible) {
                item.cantidad = nuevaCantidad;
            } else {
                alert(`Stock insuficiente. Disponible: ${stockDisponible}`);
            }
        }
        actualizarCarrito();
    };

    // Función global para eliminar del carrito
    window.eliminarDelCarrito = function(index) {
        carrito.splice(index, 1);
        actualizarCarrito();
    };

    // Añadir producto al carrito
    document.getElementById('agregar_carrito').addEventListener('click', function() {
        const nombre = document.getElementById('nombre_producto').value;
        const id = document.getElementById('nombre_producto').dataset.productId;
        const precio = parseFloat(document.getElementById('nombre_producto').dataset.precio);
        const stockDisponible = parseInt(document.getElementById('nombre_producto').dataset.stock);
        const cantidad = parseInt(document.getElementById('cantidad').value) || 1;
        
        if (!id || !nombre) {
            alert('Por favor, selecciona un producto válido');
            return;
        }
        
        if (cantidad <= 0) {
            alert('La cantidad debe ser mayor a 0');
            return;
        }
        
        if (cantidad > stockDisponible) {
            alert(`Stock insuficiente. Disponible: ${stockDisponible}`);
            return;
        }
        
        let existente = carrito.find(item => item.id == id);
        if (existente) {
            const nuevaCantidad = existente.cantidad + cantidad;
            if (nuevaCantidad <= stockDisponible) {
                existente.cantidad = nuevaCantidad;
            } else {
                alert(`Stock insuficiente. Disponible: ${stockDisponible}`);
                return;
            }
        } else {
            carrito.push({
                id: id, 
                nombre: nombre, 
                precio: precio, 
                cantidad: cantidad,
                stockOriginal: stockDisponible
            });
        }
        
        actualizarCarrito();
        document.getElementById('nombre_producto').value = '';
        document.getElementById('nombre_producto').dataset.productId = '';
        document.getElementById('cantidad').value = 1;
        document.getElementById('info_producto').innerHTML = '';
        document.getElementById('sugerencias').classList.add('hidden');
    });

    // Buscar producto por código de barras
    document.getElementById('buscar_codigo').addEventListener('click', function() {
        const codigo = document.getElementById('codigo_barras').value;
        if (!codigo) {
            alert('Ingresa un código de barras');
            return;
        }
        
        const producto = productos.find(p => p.codigo === codigo);
        if (producto) {
            document.getElementById('nombre_producto').value = producto.nombre;
            document.getElementById('nombre_producto').dataset.productId = producto.id;
            document.getElementById('nombre_producto').dataset.precio = producto.precio;
            document.getElementById('nombre_producto').dataset.stock = producto.stock;
            document.getElementById('cantidad').focus();
            mostrarInfoProducto(producto);
        } else {
            alert('Producto no encontrado');
        }
    });

    // Forma de pago
    document.getElementById('pago_efectivo').addEventListener('click', function() {
        document.getElementById('efectivo_extra').classList.remove('hidden');
    });

    document.getElementById('pago_tarjeta').addEventListener('click', function() {
        document.getElementById('efectivo_extra').classList.add('hidden');
        document.getElementById('monto_entregado').value = '';
        document.getElementById('vuelto').textContent = '$ 0';
    });

    // Calcular vuelto
    document.getElementById('monto_entregado').addEventListener('input', function() {
        let total = parseInt(document.getElementById('total').textContent.replace(/[^\d]/g, '')) || 0;
        let entregado = parseInt(this.value) || 0;
        let vuelto = entregado - total;
        document.getElementById('vuelto').textContent = `$ ${vuelto > 0 ? vuelto.toLocaleString('es-CL') : '0'}`;
    });

    // Confirmación de venta
    document.getElementById('btn_vender').addEventListener('click', function() {
        if (carrito.length === 0) {
            alert('El carrito está vacío');
            return;
        }

        const rutVenta = document.getElementById('rut_cliente').value;
        if (rutVenta && !validarRut(rutVenta)) {
            alert('RUT del cliente inválido. Debe ser formato 12345678-5 o 1-9 y dígito verificador válido.');
            return;
        }

        // Si es efectivo, valida monto entregado
        if (!document.getElementById('efectivo_extra').classList.contains('hidden')) {
            let total = parseFloat(document.getElementById('total').textContent.replace(/[^\d.]/g, '')) || 0;
            let entregado = parseFloat(document.getElementById('monto_entregado').value) || 0;
            if (entregado < total) {
                alert('El monto entregado es insuficiente');
                return;
            }
        }
        document.getElementById('modal_confirmacion').classList.remove('hidden');
    });

    document.getElementById('cancelar_venta').addEventListener('click', function() {
        document.getElementById('modal_confirmacion').classList.add('hidden');
    });

    document.getElementById('confirmar_venta').addEventListener('click', function() {
        // Procesar la venta
        const ventaData = {
            carrito: carrito,
            cliente_dni: document.getElementById('rut_cliente').value || null,
        };

        fetch('/ventas/procesar-venta/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(ventaData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                document.getElementById('modal_confirmacion').classList.add('hidden');
                mostrarVoucher(data);
                // Reiniciar todo después de mostrar el voucher
                carrito = [];
                actualizarCarrito();
                document.getElementById('monto_entregado').value = '';
                document.getElementById('vuelto').textContent = '$ 0';
                document.getElementById('rut_cliente').value = '';
            } else {
                alert('Error al procesar la venta: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al procesar la venta');
        });
    });

    // Gestión de clientes
    document.getElementById('btn_nuevo_cliente').addEventListener('click', function() {
        document.getElementById('modal_cliente').classList.remove('hidden');
        document.getElementById('cliente_error').textContent = '';
    });

    document.getElementById('cancelar_cliente').addEventListener('click', function() {
        document.getElementById('modal_cliente').classList.add('hidden');
    });

    document.getElementById('form_cliente').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        fetch('/ventas/registrar-cliente/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                document.getElementById('rut_cliente').value = data.cliente.dni;
                document.getElementById('modal_cliente').classList.add('hidden');
                this.reset();
            } else {
                document.getElementById('cliente_error').textContent = 'Error al registrar cliente';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            document.getElementById('cliente_error').textContent = 'Error al registrar cliente';
        });
    });

    // Función para generar el HTML del voucher
    function generarHTMLVoucher(ventaData) {
        let subtotal = 0;
        let productosHTML = carrito.map(item => {
            subtotal += item.precio * item.cantidad;
            return `<li class="flex justify-between">
                        <span>${item.nombre} x${item.cantidad}</span>
                        <span>$ ${(item.precio * item.cantidad).toLocaleString('es-CL')}</span>
                    </li>`;
        }).join('');
        
        let usuario = typeof usuarioActual !== 'undefined' ? usuarioActual : 'Cajero/a';
        let iva = subtotal * 0.19;
        let total = subtotal + iva;
        let rut = document.getElementById('rut_cliente').value || 'Consumidor final';
        let fecha = new Date().toLocaleString('es-CL');
        
        return `
            <div>
                <div class="mb-2"><strong>Fecha:</strong> ${fecha}</div>
                <div class="mb-2"><strong>Cliente:</strong> ${rut}</div>
                <div class="mb-2"><strong>Factura:</strong> ${ventaData.numero_factura}</div>
                <div class="mb-2"><strong>Cajero/a:</strong> ${usuario}</div>
                <hr class="my-2">
                <div>
                    <strong>Productos:</strong>
                    <ul class="mb-2 space-y-1">${productosHTML}</ul>
                </div>
                <hr class="my-2">
                <div class="flex justify-between"><span>Subtotal:</span><span>$ ${subtotal.toLocaleString('es-CL')}</span></div>
                <div class="flex justify-between"><span>IVA (19%):</span><span>$ ${iva.toLocaleString('es-CL')}</span></div>
                <div class="flex justify-between font-bold text-green-700"><span>Total:</span><span>$ ${total.toLocaleString('es-CL')}</span></div>
            </div>
        `;
    }

    // Mostrar voucher
    function mostrarVoucher(ventaData) {
        document.getElementById('voucher_detalle').innerHTML = generarHTMLVoucher(ventaData);
        document.getElementById('modal_voucher').classList.remove('hidden');
    }

    // Cerrar voucher
    document.getElementById('cerrar_voucher').addEventListener('click', function() {
        document.getElementById('modal_voucher').classList.add('hidden');
    });

    // Previsualización desde el modal de confirmación
    const previsualizarBtn = document.getElementById('previsualizar_voucher');
    if (previsualizarBtn) {
        previsualizarBtn.addEventListener('click', function() {
            const ventaData = { numero_factura: 'PREVIEW-001' };
            mostrarVoucher(ventaData);
        });
    }

    // Cerrar sugerencias al hacer clic fuera
    document.addEventListener('click', function(e) {
        if (!e.target.closest('#buscador') && !e.target.closest('#sugerencias')) {
            document.getElementById('sugerencias').classList.add('hidden');
        }
    });

    function validarRut(rut) {
        if (!/^[0-9]+[-|‐]{1}[0-9kK]{1}$/.test(rut)) return false;
        let tmp = rut.split('-');
        let digv = tmp[1];
        let rut_limpio = tmp[0];
        if (digv == 'K') digv = 'k';
        return (dv(rut_limpio) == digv);
    }

    function dv(T) {
        let M = 0, S = 1;
        for (; T; T = Math.floor(T / 10)) S = (S + T % 10 * (9 - M++ % 6)) % 11;
        return S ? S - 1 : 'k';
    }

    // Función para CSRF
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Inicializar
    actualizarCarrito();
});
