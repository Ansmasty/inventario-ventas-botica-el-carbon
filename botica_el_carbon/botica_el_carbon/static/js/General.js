function mostrarErrorSwal(mensaje) {
    Swal.fire({
        icon: 'error',
        title: 'Error',
        text: mensaje,
        confirmButtonColor: '#2563eb'
    });
}

function mostrarMensajeSwal(mensaje) {
    Swal.fire({
        icon: 'info',
        title: 'Aviso',
        text: mensaje,
        confirmButtonColor: '#2563eb'
    });
}