document.addEventListener('DOMContentLoaded', function() {
    let carrito = [];
    let productos = [
        // Simulación de productos. Reemplaza por AJAX en producción.
        {id: 1, nombre: "Paracetamol 500mg", precio: 600},
        {id: 2, nombre: "Ibuprofeno 400mg", precio: 800},
        {id: 3, nombre: "Vitamina C", precio: 1200},
    ];

    function actualizarCarrito() {
        const lista = document.getElementById('carrito-lista');
        lista.innerHTML = '';
        let subtotal = 0;
        carrito.forEach(item => {
            subtotal += item.precio * item.cantidad;
            const li = document.createElement('li');
            li.className = "flex justify-between items-center border-b pb-2";
            li.innerHTML = `<span class="font-medium">${item.nombre}</span>
                            <span class="text-gray-500">x${item.cantidad}</span>
                            <span class="font-semibold text-green-600">$ ${(item.precio * item.cantidad).toLocaleString('es-CL')}</span>`;
            lista.appendChild(li);
        });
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

    // Autocompletado de productos
    document.getElementById('buscador').addEventListener('input', function() {
        const query = this.value.toLowerCase();
        const sugerencias = productos.filter(p => p.nombre.toLowerCase().includes(query));
        const menu = document.getElementById('sugerencias');
        menu.innerHTML = '';
        if (query && sugerencias.length) {
            menu.classList.remove('hidden');
            sugerencias.forEach(p => {
                const li = document.createElement('li');
                li.className = "px-4 py-2 hover:bg-blue-100 cursor-pointer";
                li.textContent = p.nombre;
                li.onclick = () => {
                    document.getElementById('nombre_producto').value = p.nombre;
                    document.getElementById('nombre_producto').dataset.productId = p.id;
                    document.getElementById('cantidad').focus();
                    menu.classList.add('hidden');
                };
                menu.appendChild(li);
            });
        } else {
            menu.classList.add('hidden');
        }
    });

    // Añadir producto al carrito
    document.getElementById('agregar_carrito').addEventListener('click', function() {
        const nombre = document.getElementById('nombre_producto').value;
        const id = document.getElementById('nombre_producto').dataset.productId;
        const cantidad = parseInt(document.getElementById('cantidad').value) || 1;
        const producto = productos.find(p => p.id == id);
        if (producto && cantidad > 0) {
            let existente = carrito.find(item => item.id == id);
            if (existente) {
                existente.cantidad += cantidad;
            } else {
                carrito.push({id: producto.id, nombre: producto.nombre, precio: producto.precio, cantidad: cantidad});
            }
            actualizarCarrito();
            document.getElementById('nombre_producto').value = '';
            document.getElementById('nombre_producto').dataset.productId = '';
            document.getElementById('cantidad').value = 1;
        }
    });

    // Buscar producto por código de barras (simulado)
    document.getElementById('buscar_codigo').addEventListener('click', function() {
        const codigo = document.getElementById('codigo_barras').value;
        const producto = productos.find(p => p.id == codigo);
        if (producto) {
            document.getElementById('nombre_producto').value = producto.nombre;
            document.getElementById('nombre_producto').dataset.productId = producto.id;
            document.getElementById('cantidad').focus();
        }
    });

    // Forma de pago
    document.getElementById('pago_efectivo').addEventListener('click', function() {
        document.getElementById('efectivo_extra').classList.remove('hidden');
    });
    document.getElementById('pago_tarjeta').addEventListener('click', function() {
        document.getElementById('efectivo_extra').classList.add('hidden');
        document.getElementById('monto_entregado').value = '';
        document.getElementById('vuelto').textContent = '₡ 0.00';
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
        document.getElementById('modal_confirmacion').classList.add('hidden');
        mostrarVoucher(); // Genera el voucher con los datos actuales
        // Reiniciar todo después de mostrar el voucher
        carrito = [];
        actualizarCarrito();
        document.getElementById('monto_entregado').value = '';
        document.getElementById('vuelto').textContent = '$ 0';
    });


    document.getElementById('btn_nuevo_cliente').addEventListener('click', function() {
        document.getElementById('modal_cliente').classList.remove('hidden');
        document.getElementById('cliente_error').textContent = '';
    });

    // Cerrar modal de cliente
    document.getElementById('cancelar_cliente').addEventListener('click', function() {
        document.getElementById('modal_cliente').classList.add('hidden');
    });

    // Enviar formulario de cliente por AJAX
    document.getElementById('form_cliente').addEventListener('submit', function(e) {
        e.preventDefault();
        const rutInput = document.getElementById('id_dni')
        if (rutInput && rutInput.value && !validarRut(rutInput.value)) {
            document.getElementById('cliente_error').textContent = 'RUT inválido. Debe ser formato 12345678-5 o 1-9 y dígito verificador válido.';
            return;
        }
        const formData = new FormData(this);
        fetch('/ventas/registrar-cliente/', {
            method: 'POST',
            headers: {'X-CSRFToken': getCookie('csrftoken')},
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                document.getElementById('modal_cliente').classList.add('hidden');
                document.getElementById('rut_cliente').value = data.cliente.dni;
            } else {
                document.getElementById('cliente_error').textContent = 'Error: ' + Object.values(data.errors).join(', ');
            }
        })
        .catch(() => {
            document.getElementById('cliente_error').textContent = 'Error al registrar cliente.';
        });
    });

        // Función para generar el HTML del voucher
    function generarHTMLVoucher() {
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
    function mostrarVoucher() {
        document.getElementById('voucher_detalle').innerHTML = generarHTMLVoucher();
        document.getElementById('modal_voucher').classList.remove('hidden');
    }



    // Cerrar voucher
    document.getElementById('cerrar_voucher').addEventListener('click', function() {
        document.getElementById('modal_voucher').classList.add('hidden');
    });

    // (Opcional) Previsualización desde el modal de confirmación
    const previsualizarBtn = document.getElementById('previsualizar_voucher');
    if (previsualizarBtn) {
        previsualizarBtn.addEventListener('click', function() {
            mostrarVoucher();
        });
    }

    function validarRut(rut) {
    rut = rut.replace(/\./g, '').replace(/-/g, '').toUpperCase();
    if (!/^\d{1,8}[0-9K]$/.test(rut)) return false;
    let cuerpo = rut.slice(0, -1);
    let dv = rut.slice(-1);
    let suma = 0, multiplo = 2;
    for (let i = cuerpo.length - 1; i >= 0; i--) {
        suma += parseInt(cuerpo[i]) * multiplo;
        multiplo = multiplo < 7 ? multiplo + 1 : 2;
    }
    let dvEsperado = 11 - (suma % 11);
    dvEsperado = dvEsperado === 11 ? '0' : dvEsperado === 10 ? 'K' : dvEsperado.toString();
    return dv === dvEsperado;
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
}});
