// Función para seleccionar un grupo
function selectGroup(groupId, groupName) {
    // Seleccionar el grupo en el dropdown
    const groupSelect = document.getElementById('user_group');
    groupSelect.value = groupId;
    
    // Aplicar estilo para indicar que está seleccionado
    const selectElement = document.getElementById('user_group');
    selectElement.classList.add('border-blue-500');
    
    // Mensaje suave de notificación con animación
    const messageContainer = document.createElement('div');
    messageContainer.className = 'fixed top-4 right-4 bg-blue-100 border-l-4 border-blue-500 text-blue-700 p-4 rounded shadow-md transition-opacity duration-500';
    messageContainer.style.opacity = '0';
    messageContainer.innerHTML = `<p>Grupo "${groupName}" seleccionado</p>`;
    document.body.appendChild(messageContainer);
    
    // Animación para mostrar y ocultar el mensaje
    setTimeout(() => { messageContainer.style.opacity = '1'; }, 10);
    setTimeout(() => { 
        messageContainer.style.opacity = '0';
        setTimeout(() => {
            document.body.removeChild(messageContainer);
        }, 500);
    }, 3000);
    
    // Scroll hasta el formulario de creación de usuario
    const createUserForm = document.querySelector('form[name="create_user_form"]');
    if (createUserForm) {
        createUserForm.scrollIntoView({ behavior: 'smooth' });
    }
}

// Funciones para gestión de roles
function openRoleModal() {
    const modal = document.getElementById('modal-crear-rol');
    if (modal) {
        modal.classList.remove('hidden');
        modal.classList.add('fade-in');
        
        // Enfocar el primer input
        setTimeout(() => {
            const firstInput = modal.querySelector('input, select, textarea');
            if (firstInput) firstInput.focus();
        }, 100);
    }
    
    // Configurar el formulario si no está configurado
    const form = document.getElementById('roleForm');
    if (form && !form.hasAttribute('data-configured')) {
        form.setAttribute('data-configured', 'true');
        form.addEventListener('submit', handleCreateRole);
    }
}

function editRole(roleId) {
    // Simular datos del rol (reemplazar con llamada al backend)
    const roleData = {
        id: roleId,
        name: 'Rol Ejemplo',
        description: 'Descripción del rol'
    };
    
    const modal = document.getElementById('modal-editar-rol');
    if (modal) {
        // Llenar el formulario con los datos existentes
        document.getElementById('editRoleId').value = roleData.id;
        document.getElementById('editRoleName').value = roleData.name;
        document.getElementById('editRoleDescription').value = roleData.description;
        
        modal.classList.remove('hidden');
        modal.classList.add('fade-in');
        
        // Enfocar el primer input
        setTimeout(() => {
            document.getElementById('editRoleName').focus();
        }, 100);
    }
    
    // Configurar el formulario si no está configurado
    const form = document.getElementById('editRoleForm');
    if (form && !form.hasAttribute('data-configured')) {
        form.setAttribute('data-configured', 'true');
        form.addEventListener('submit', handleEditRole);
    }
}

function deleteRole(roleId) {
    if (confirm('¿Estás seguro de que quieres eliminar este rol?')) {
        // Simular eliminación (conectar con backend)
        showNotification('Rol eliminado exitosamente', 'success');
        setTimeout(() => location.reload(), 1500);
    }
}

// Funciones para gestión de usuarios
function openUserModal() {
    const modal = document.getElementById('modal-crear-usuario');
    if (modal) {
        modal.classList.remove('hidden');
        modal.classList.add('fade-in');
        
        // Enfocar el primer input
        setTimeout(() => {
            const firstInput = modal.querySelector('input, select, textarea');
            if (firstInput) firstInput.focus();
        }, 100);
    }
    
    // Configurar el formulario si no está configurado
    const form = document.getElementById('userForm');
    if (form && !form.hasAttribute('data-configured')) {
        form.setAttribute('data-configured', 'true');
        form.addEventListener('submit', handleCreateUser);
    }
}

function editUser(userId) {
    // Simular datos del usuario (reemplazar con llamada al backend)
    const userData = {
        id: userId,
        username: 'usuario_ejemplo',
        email: 'usuario@ejemplo.com',
        role: 'vendedor'
    };
    
    const modal = document.getElementById('modal-editar-usuario');
    if (modal) {
        // Llenar el formulario con los datos existentes
        document.getElementById('editUserId').value = userData.id;
        document.getElementById('editUsername').value = userData.username;
        document.getElementById('editEmail').value = userData.email;
        document.getElementById('editUserRole').value = userData.role;
        
        modal.classList.remove('hidden');
        modal.classList.add('fade-in');
        
        // Enfocar el primer input
        setTimeout(() => {
            document.getElementById('editUsername').focus();
        }, 100);
    }
    
    // Configurar el formulario si no está configurado
    const form = document.getElementById('editUserForm');
    if (form && !form.hasAttribute('data-configured')) {
        form.setAttribute('data-configured', 'true');
        form.addEventListener('submit', handleEditUser);
    }
}

function deleteUser(userId) {
    if (confirm('¿Estás seguro de que quieres eliminar este usuario?')) {
        showNotification('Usuario eliminado exitosamente', 'success');
        setTimeout(() => location.reload(), 1500);
    }
}

// Manejadores de eventos para formularios
function handleCreateRole(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    // Simular creación de rol (aquí conectarías con el backend)
    showNotification(`Rol "${formData.get('name')}" creado exitosamente`, 'success');
    closeModal('modal-crear-rol');
    
    // Recargar la tabla de roles (temporal hasta conectar backend)
    setTimeout(() => {
        location.reload();
    }, 1500);
}

function handleEditRole(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    showNotification(`Rol "${formData.get('name')}" actualizado exitosamente`, 'success');
    closeModal('modal-editar-rol');
    setTimeout(() => location.reload(), 1500);
}

function handleCreateUser(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const password = formData.get('password');
    
    if (password.length < 8) {
        showNotification('La contraseña debe tener al menos 8 caracteres', 'error');
        return;
    }
    
    showNotification(`Usuario "${formData.get('username')}" creado exitosamente`, 'success');
    closeModal('modal-crear-usuario');
    setTimeout(() => location.reload(), 1500);
}

function handleEditUser(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    showNotification(`Usuario "${formData.get('username')}" actualizado exitosamente`, 'success');
    closeModal('modal-editar-usuario');
    setTimeout(() => location.reload(), 1500);
}

// Funciones auxiliares
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('hidden');
        modal.classList.remove('fade-in');
    }
}

function showNotification(message, type = 'info') {
    const bgColor = type === 'success' ? 'bg-green-100 border-green-500 text-green-700' : 
                   type === 'error' ? 'bg-red-100 border-red-500 text-red-700' : 
                   'bg-blue-100 border-blue-500 text-blue-700';
    
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 ${bgColor} border-l-4 p-4 rounded shadow-md transition-opacity duration-500 z-50`;
    notification.style.opacity = '0';
    notification.innerHTML = `<p>${message}</p>`;
    document.body.appendChild(notification);
    
    setTimeout(() => { notification.style.opacity = '1'; }, 10);
    setTimeout(() => { 
        notification.style.opacity = '0';
        setTimeout(() => {
            if (notification.parentNode) {
                document.body.removeChild(notification);
            }
        }, 500);
    }, 3000);
}

// Inicializar eventos globales
document.addEventListener('DOMContentLoaded', function() {
    // Cerrar modales con Escape
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const openModal = document.querySelector('.modal-overlay:not(.hidden)');
            if (openModal) {
                closeModal(openModal.id);
            }
        }
    });
    
    // Cerrar modales al hacer clic en el overlay
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal-overlay')) {
            closeModal(e.target.id);
        }
    });
});