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
        confirmButtonColor: '#2563eb',
        timer: 4000, 
        timerProgressBar: true
    });
}


function mostrarMensajeSwalYRedirigir(mensaje, url) {
    Swal.fire({
        icon: 'info',
        title: 'Aviso',
        text: mensaje,
        confirmButtonColor: '#2563eb'
    }).then(function() {
        window.location.href = url;
    });
}