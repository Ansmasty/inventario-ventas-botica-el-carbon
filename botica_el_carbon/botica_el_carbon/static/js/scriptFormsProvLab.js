// Autocomplete y Modales para Inventario
class InventarioUI {
    constructor() {
        this.init();
    }

    init() {
        this.setupAutocomplete();
        this.setupModalEvents();
    }

    // === FUNCIONES DE AUTOCOMPLETE ===
    setupAutocomplete() {
        // Configurar autocomplete para laboratorios
        const laboratorioInput = document.querySelector('#id_Laboratorio');
        if (laboratorioInput) {
            this.createAutocomplete(
                laboratorioInput,
                '#laboratorio-dropdown',
                window.buscarLaboratorioUrl || '/inventario/buscar-laboratorio-ajax/'
            );
        }

        // Configurar autocomplete para proveedores
        const proveedorInput = document.querySelector('#id_Proveedor');
        if (proveedorInput) {
            this.createAutocomplete(
                proveedorInput,
                '#proveedor-dropdown',
                window.buscarProveedorUrl || '/inventario/buscar-proveedor-ajax/'
            );
        }
    }

    createAutocomplete(input, dropdownSelector, ajaxUrl) {
        const dropdown = document.querySelector(dropdownSelector);
        if (!dropdown) return;

        let timeout;
        let isOpen = false;

        // Mostrar resultados al hacer focus
        input.addEventListener('focus', () => {
            this.fetchAndShowResults(ajaxUrl, '', dropdown);
        });

        // Buscar mientras se escribe
        input.addEventListener('input', (e) => {
            clearTimeout(timeout);
            const term = e.target.value.trim();

            timeout = setTimeout(() => {
                this.fetchAndShowResults(ajaxUrl, term, dropdown);
            }, 300);
        });

        // Manejar navegación con teclado
        input.addEventListener('keydown', (e) => {
            if (!isOpen) return;

            const items = dropdown.querySelectorAll('.autocomplete-item');
            const activeItem = dropdown.querySelector('.autocomplete-item.active');
            let currentIndex = Array.from(items).indexOf(activeItem);

            switch (e.key) {
                case 'ArrowDown':
                    e.preventDefault();
                    currentIndex = currentIndex < items.length - 1 ? currentIndex + 1 : 0;
                    this.setActiveItem(items, currentIndex);
                    break;
                case 'ArrowUp':
                    e.preventDefault();
                    currentIndex = currentIndex > 0 ? currentIndex - 1 : items.length - 1;
                    this.setActiveItem(items, currentIndex);
                    break;
                case 'Enter':
                    e.preventDefault();
                    if (activeItem) {
                        this.selectItem(input, activeItem, dropdown);
                    }
                    break;
                case 'Escape':
                    this.hideDropdown(dropdown);
                    break;
            }
        });

        // Cerrar al hacer clic fuera
        document.addEventListener('click', (e) => {
            if (!input.contains(e.target) && !dropdown.contains(e.target)) {
                this.hideDropdown(dropdown);
                isOpen = false;
            }
        });

        // Actualizar estado cuando se muestra/oculta
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                if (mutation.type === 'attributes' && mutation.attributeName === 'style') {
                    isOpen = dropdown.style.display !== 'none';
                }
            });
        });
        observer.observe(dropdown, { attributes: true });
    }

    async fetchAndShowResults(url, term, dropdown) {
        try {
            const response = await fetch(`${url}?term=${encodeURIComponent(term)}`);
            if (!response.ok) throw new Error('Error en la respuesta del servidor');
            
            const data = await response.json();
            this.showDropdown(dropdown, data);
        } catch (error) {
            console.error('Error en autocomplete:', error);
            this.hideDropdown(dropdown);
        }
    }

    showDropdown(dropdown, items) {
        dropdown.innerHTML = '';
        
        if (!items || items.length === 0) {
            const noResults = document.createElement('div');
            noResults.className = 'autocomplete-item text-gray-500';
            noResults.textContent = 'No se encontraron resultados';
            dropdown.appendChild(noResults);
        } else {
            items.forEach((item, index) => {
                const div = document.createElement('div');
                div.className = 'autocomplete-item';
                if (index === 0) div.classList.add('active');
                
                div.textContent = item.nombre || item.value;
                div.addEventListener('click', () => {
                    this.selectItem(dropdown.previousElementSibling, div, dropdown);
                });
                dropdown.appendChild(div);
            });
        }

        dropdown.style.display = 'block';
        dropdown.classList.add('slide-down');
    }

    hideDropdown(dropdown) {
        dropdown.style.display = 'none';
        dropdown.classList.remove('slide-down');
    }

    setActiveItem(items, index) {
        items.forEach((item, i) => {
            item.classList.toggle('active', i === index);
        });
    }

    selectItem(input, item, dropdown) {
        if (item.textContent === 'No se encontraron resultados') return;
        
        input.value = item.textContent;
        this.hideDropdown(dropdown);
        input.focus();
    }

    // === FUNCIONES DE MODALES ===
    setupModalEvents() {
        // Event listeners para abrir modales
        document.addEventListener('click', (e) => {
            if (e.target.matches('[data-modal]')) {
                e.preventDefault();
                const modalType = e.target.dataset.modal;
                this.openModal(modalType);
            }

            if (e.target.matches('[data-close-modal]')) {
                e.preventDefault();
                const modalId = e.target.dataset.closeModal;
                this.closeModal(modalId);
            }
        });

        // Cerrar modal con Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                const openModal = document.querySelector('.modal-overlay:not(.hidden)');
                if (openModal) {
                    this.closeModal(openModal.id);
                }
            }
        });

        // Cerrar modal al hacer clic en el overlay
        document.addEventListener('click', (e) => {
            if (e.target.matches('.modal-overlay')) {
                this.closeModal(e.target.id);
            }
        });
    }

    async openModal(modalType) {
        const modalId = `modal-${modalType}`;
        const modal = document.getElementById(modalId);
        const contentContainer = document.getElementById(`${modalType}-form-content`);

        if (!modal || !contentContainer) {
            console.error(`Modal ${modalId} no encontrado`);
            return;
        }

        try {
            // Mostrar loading
            contentContainer.innerHTML = '<div class="text-center py-4">Cargando...</div>';
            modal.classList.remove('hidden');

            // Obtener el formulario
            const url = modalType === 'laboratorio' 
                ? window.crearLaboratorioUrl || '/inventario/laboratorios/crear/'
                : window.crearProveedorUrl || '/inventario/proveedores/crear/';

            const response = await fetch(`${url}?modal=1`);
            if (!response.ok) throw new Error('Error al cargar el formulario');

            const html = await response.text();
            contentContainer.innerHTML = html;

            // Configurar el formulario del modal
            this.setupModalForm(modalType, contentContainer);

            // Animación de entrada
            modal.querySelector('.modal-content')?.classList.add('fade-in');

        } catch (error) {
            console.error('Error al abrir modal:', error);
            contentContainer.innerHTML = '<div class="text-red-500 text-center py-4">Error al cargar el formulario</div>';
        }
    }

    setupModalForm(modalType, container) {
        const form = container.querySelector('form');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.submitModalForm(modalType, form);
        });

        // Enfocar el primer input
        const firstInput = form.querySelector('input, select, textarea');
        if (firstInput) {
            setTimeout(() => firstInput.focus(), 100);
        }
    }

    async submitModalForm(modalType, form) {
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn?.textContent || '';

        try {
            // Mostrar estado de carga
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.textContent = 'Guardando...';
            }

            const formData = new FormData(form);
            
            // Obtener la URL correcta
            const url = modalType === 'laboratorio' 
                ? window.crearLaboratorioUrl || '/inventario/laboratorios/crear/'
                : window.crearProveedorUrl || '/inventario/proveedores/crear/';

            console.log('Enviando formulario a:', `${url}?modal=1`);
            console.log('Datos del formulario:', Object.fromEntries(formData));

            const response = await fetch(`${url}?modal=1`, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                }
            });

            console.log('Respuesta del servidor:', response.status);
            
            if (!response.ok) {
                throw new Error(`Error del servidor: ${response.status}`);
            }

            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                const data = await response.json();
                console.log('Datos de respuesta JSON:', data);

                if (data.success) {
                    // Éxito: actualizar el input correspondiente
                    const inputId = modalType === 'laboratorio' ? '#id_Laboratorio' : '#id_Proveedor';
                    const input = document.querySelector(inputId);
                    
                    if (input && data[modalType]) {
                        input.value = data[modalType].nombre;
                    }

                    this.closeModal(`modal-${modalType}`);
                    this.showNotification(`${this.capitalizeFirst(modalType)} creado exitosamente`, 'success');

                } else {
                    // Error: mostrar errores en el formulario
                    this.displayFormErrors(form, data.errors || {});
                }
            } else {
                // Si no es JSON, probablemente es HTML con errores
                const html = await response.text();
                console.log('Respuesta HTML:', html);
                container.innerHTML = html;
                this.setupModalForm(modalType, container);
            }

        } catch (error) {
            console.error('Error al enviar formulario:', error);
            this.showNotification('Error al guardar. Intenta nuevamente.', 'error');
        } finally {
            // Restaurar botón
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = originalText;
            }
        }
    }

    displayFormErrors(form, errors) {
        // Limpiar errores previos
        form.querySelectorAll('.form-error').forEach(error => error.remove());

        // Mostrar nuevos errores
        Object.entries(errors).forEach(([field, messages]) => {
            const input = form.querySelector(`[name="${field}"]`);
            if (input && messages.length > 0) {
                const errorDiv = document.createElement('div');
                errorDiv.className = 'form-error';
                errorDiv.textContent = Array.isArray(messages) ? messages[0] : messages;
                input.parentNode.appendChild(errorDiv);
            }
        });
    }

    closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('hidden');
            modal.querySelector('.modal-content')?.classList.remove('fade-in');
        }
    }

    showNotification(message, type = 'info') {
        // Crear notificación temporal
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 ${
            type === 'success' ? 'bg-green-500 text-white' :
            type === 'error' ? 'bg-red-500 text-white' :
            'bg-blue-500 text-white'
        }`;
        notification.textContent = message;

        document.body.appendChild(notification);

        // Animación de entrada
        notification.style.transform = 'translateX(100%)';
        notification.style.transition = 'transform 0.3s ease';
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 10);

        // Remover después de 3 segundos
        setTimeout(() => {
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }

    capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
}

// Funciones globales para compatibilidad
window.abrirModalLaboratorio = function() {
    if (window.inventarioUI) {
        window.inventarioUI.openModal('laboratorio');
    }
};

window.abrirModalProveedor = function() {
    if (window.inventarioUI) {
        window.inventarioUI.openModal('proveedor');
    }
};

window.cerrarModal = function(modalId) {
    if (window.inventarioUI) {
        window.inventarioUI.closeModal(modalId);
    }
};

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    window.inventarioUI = new InventarioUI();
});