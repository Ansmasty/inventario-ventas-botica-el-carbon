// Monitor de Stock Crítico
class StockMonitor {
    constructor() {
        this.checkInterval = 30000; // 30 segundos
        this.init();
    }

    init() {
        this.checkStockStatus();
        // Verificar cada 30 segundos
        setInterval(() => {
            this.checkStockStatus();
        }, this.checkInterval);
    }

    async checkStockStatus() {
        try {
            const response = await fetch('/inventario/check-stock-status/');
            const data = await response.json();
            
            if (data.critical_count > 0) {
                this.showStockAlert(data);
            }
        } catch (error) {
            console.error('Error checking stock status:', error);
        }
    }

    showStockAlert(data) {
        // Solo mostrar si no hay una notificación visible
        if (document.querySelector('.stock-alert-notification')) {
            return;
        }

        const notification = document.createElement('div');
        notification.className = 'stock-alert-notification fixed top-4 right-4 bg-orange-500 text-white p-4 rounded-lg shadow-lg z-50 max-w-sm';
        notification.innerHTML = `
            <div class="flex items-start">
                <i class='bx bx-error text-2xl mr-3'></i>
                <div class="flex-1">
                    <h4 class="font-bold">Stock Crítico</h4>
                    <p class="text-sm">${data.critical_count} productos necesitan reposición</p>
                    <div class="mt-2">
                        <a href="/inventario/stock-critico/" class="bg-white text-orange-500 px-2 py-1 rounded text-xs font-medium hover:bg-gray-100">
                            Ver Productos
                        </a>
                        <button onclick="this.parentElement.parentElement.parentElement.parentElement.remove()" 
                                class="bg-orange-600 text-white px-2 py-1 rounded text-xs ml-2 hover:bg-orange-700">
                            Cerrar
                        </button>
                    </div>
                </div>
            </div>
        `;

        document.body.appendChild(notification);

        // Auto-remover después de 10 segundos
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 10000);
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname.includes('/inventario/')) {
        new StockMonitor();
    }
});