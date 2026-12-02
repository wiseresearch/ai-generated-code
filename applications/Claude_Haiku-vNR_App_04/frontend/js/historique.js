// Configuration API
const API_BASE_URL = 'http://localhost:5000/api';

// État global
let currentUser = null;
let cart = [];

// Initialisation
document.addEventListener('DOMContentLoaded', () => {
    loadUser();
    loadCart();
    updateCartCount();
    
    if (currentUser) {
        loadMyOrders();
    } else {
        showEmptyState();
    }
});

// ========== COMMANDES ==========

async function searchOrder() {
    const searchTerm = document.getElementById('order-search').value.trim();
    
    if (!searchTerm) {
        showNotification('Veuillez entrer un ID ou un numéro de commande', 'error');
        return;
    }
    
    try {
        showLoader(true);
        
        const response = await fetch(`${API_BASE_URL}/orders/${searchTerm}`);
        const data = await response.json();
        
        if (data.success) {
            displaySingleOrder(data.data);
        } else {
            showNotification(data.error, 'error');
            document.getElementById('orders-container').innerHTML = '';
            showEmptyState();
        }
    } catch (error) {
        showNotification('Erreur lors de la recherche', 'error');
        console.error(error);
    } finally {
        showLoader(false);
    }
}

async function loadMyOrders() {
    if (!currentUser) {
        showNotification('Veuillez vous connecter d\'abord', 'error');
        showAuthModal();
        return;
    }
    
    try {
        showLoader(true);
        
        const response = await fetch(`${API_BASE_URL}/orders/user/${currentUser.user_id}`);
        const data = await response.json();
        
        if (data.success) {
            if (data.data.length === 0) {
                document.getElementById('orders-container').innerHTML = '';
                showEmptyState();
            } else {
                displayOrders(data.data);
            }
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors du chargement des commandes', 'error');
        console.error(error);
    } finally {
        showLoader(false);
    }
}

function displaySingleOrder(order) {
    const container = document.getElementById('orders-container');
    container.innerHTML = '';
    document.getElementById('empty-state').style.display = 'none';
    
    const orderCard = createOrderCard(order);
    container.appendChild(orderCard);
}

function displayOrders(orders) {
    const container = document.getElementById('orders-container');
    container.innerHTML = '';
    document.getElementById('empty-state').style.display = 'none';
    
    orders.forEach(order => {
        const orderCard = createOrderCard(order);
        container.appendChild(orderCard);
    });
}

function createOrderCard(order) {
    const card = document.createElement('div');
    card.className = 'order-card';
    
    const statusText = {
        'pending': '⏳ En attente',
        'confirmed': '✓ Confirmée',
        'shipped': '📦 Expédiée',
        'delivered': '✓ Livrée',
        'cancelled': '✗ Annulée'
    };
    
    const createdDate = new Date(order.created_at).toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
    
    const itemsHTML = order.items.map(item => `
        <div class="order-item">
            <div style="flex: 1;">
                <strong>${item.name}</strong>
                <div style="color: var(--secondary-color); font-size: 0.9rem;">Quantité: ${item.quantity}</div>
            </div>
            <div style="text-align: right;">
                <strong>${item.price_at_order.toFixed(2)} €</strong>
                <div style="color: var(--secondary-color); font-size: 0.9rem;">
                    Total: ${(item.price_at_order * item.quantity).toFixed(2)} €
                </div>
            </div>
        </div>
    `).join('');
    
    card.innerHTML = `
        <div class="order-header">
            <div>
                <div class="order-number"># ${order.order_number}</div>
                <div style="color: var(--secondary-color); font-size: 0.9rem;">${createdDate}</div>
            </div>
            <span class="order-status ${order.status}">${statusText[order.status] || order.status}</span>
        </div>
        
        <div style="margin: 1rem 0; padding: 1rem 0; border-top: 1px solid #ddd;">
            <div style="margin-bottom: 0.5rem;">
                <strong>Client:</strong> ${order.customer_name}
            </div>
            <div style="color: var(--secondary-color); font-size: 0.9rem;">
                ${order.customer_email}<br/>
                ${order.customer_address}<br/>
                ${order.customer_phone}
            </div>
        </div>
        
        <div class="order-items">
            ${itemsHTML}
        </div>
        
        <div class="order-totals">
            <div class="order-total-row">
                <span>Sous-total :</span>
                <strong>${order.total_amount.toFixed(2)} €</strong>
            </div>
            ${order.discount_applied > 0 ? `
                <div class="order-total-row">
                    <span>Réduction :</span>
                    <strong style="color: var(--success-color);">-${order.discount_applied.toFixed(2)} €</strong>
                </div>
            ` : ''}
            <div class="order-total-row final">
                <span>Total Final :</span>
                <strong>${order.final_amount.toFixed(2)} €</strong>
            </div>
        </div>
        
        <div style="margin-top: 1rem; display: flex; gap: 1rem;">
            <button class="btn btn-primary" onclick="showOrderDetails('${order.order_number}')" style="flex: 1;">Voir Détails</button>
            <button class="btn btn-secondary" onclick="downloadOrder('${order.order_number}')" style="flex: 1;">📄 Télécharger</button>
        </div>
    `;
    
    return card;
}

async function showOrderDetails(orderNumber) {
    try {
        const response = await fetch(`${API_BASE_URL}/orders/${orderNumber}`);
        const data = await response.json();
        
        if (data.success) {
            const order = data.data;
            const statusText = {
                'pending': '⏳ En attente',
                'confirmed': '✓ Confirmée',
                'shipped': '📦 Expédiée',
                'delivered': '✓ Livrée',
                'cancelled': '✗ Annulée'
            };
            
            const itemsHTML = order.items.map(item => `
                <tr style="border-bottom: 1px solid #ddd;">
                    <td style="padding: 0.75rem; text-align: left;">${item.name}</td>
                    <td style="padding: 0.75rem; text-align: center;">${item.quantity}</td>
                    <td style="padding: 0.75rem; text-align: right;">${item.price_at_order.toFixed(2)} €</td>
                    <td style="padding: 0.75rem; text-align: right; font-weight: bold;">${(item.price_at_order * item.quantity).toFixed(2)} €</td>
                </tr>
            `).join('');
            
            const detailContent = document.getElementById('order-detail-content');
            detailContent.innerHTML = `
                <h3 style="margin-bottom: 1rem;">Commande ${order.order_number}</h3>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 2rem; padding: 1rem; background: var(--light); border-radius: 4px;">
                    <div>
                        <strong>Date:</strong> ${new Date(order.created_at).toLocaleDateString('fr-FR')}
                    </div>
                    <div>
                        <strong>Status:</strong> <span class="order-status ${order.status}" style="padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.9rem;">${statusText[order.status]}</span>
                    </div>
                </div>
                
                <div style="margin-bottom: 2rem;">
                    <h4 style="margin-bottom: 0.5rem;">Informations de livraison</h4>
                    <p>${order.customer_name}</p>
                    <p>${order.customer_address}</p>
                    <p>${order.customer_email}</p>
                    <p>${order.customer_phone}</p>
                </div>
                
                <div style="margin-bottom: 2rem;">
                    <h4 style="margin-bottom: 1rem;">Articles</h4>
                    <table style="width: 100%; border-collapse: collapse;">
                        <thead>
                            <tr style="background-color: var(--light); border-bottom: 2px solid #ddd;">
                                <th style="padding: 0.75rem; text-align: left;">Produit</th>
                                <th style="padding: 0.75rem; text-align: center;">Quantité</th>
                                <th style="padding: 0.75rem; text-align: right;">Prix Unitaire</th>
                                <th style="padding: 0.75rem; text-align: right;">Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${itemsHTML}
                        </tbody>
                    </table>
                </div>
                
                <div style="background: var(--light); padding: 1rem; border-radius: 4px;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span>Sous-total:</span>
                        <strong>${order.total_amount.toFixed(2)} €</strong>
                    </div>
                    ${order.discount_applied > 0 ? `
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem; color: var(--success-color);">
                            <span>Réduction:</span>
                            <strong>-${order.discount_applied.toFixed(2)} €</strong>
                        </div>
                    ` : ''}
                    <div style="display: flex; justify-content: space-between; padding-top: 0.5rem; border-top: 2px solid #ddd; font-weight: bold; font-size: 1.1rem;">
                        <span>Total:</span>
                        <strong>${order.final_amount.toFixed(2)} €</strong>
                    </div>
                </div>
            `;
            
            document.getElementById('detail-order-number').textContent = `Commande ${order.order_number}`;
            openModal('order-detail-modal');
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors du chargement des détails', 'error');
        console.error(error);
    }
}

function downloadOrder(orderNumber) {
    showNotification('Fonction de téléchargement PDF en cours de développement', 'info');
    // À implémenter avec une libraire comme jsPDF
}

// ========== AUTHENTIFICATION ==========

function showAuthModal() {
    if (currentUser) {
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('register-form').style.display = 'none';
        document.getElementById('user-profile').style.display = 'block';
        document.getElementById('user-name').textContent = currentUser.username;
        document.getElementById('user-email').textContent = currentUser.email;
    } else {
        document.getElementById('login-form').style.display = 'block';
        document.getElementById('register-form').style.display = 'none';
        document.getElementById('user-profile').style.display = 'none';
        document.getElementById('auth-title').textContent = 'Connexion';
        document.getElementById('login-username').value = '';
        document.getElementById('login-password').value = '';
    }
    
    openModal('auth-modal');
}

function toggleAuthForm() {
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const title = document.getElementById('auth-title');
    
    if (loginForm.style.display === 'none') {
        loginForm.style.display = 'block';
        registerForm.style.display = 'none';
        title.textContent = 'Connexion';
    } else {
        loginForm.style.display = 'none';
        registerForm.style.display = 'block';
        title.textContent = 'Inscription';
    }
}

async function loginUser() {
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;
    
    if (!username || !password) {
        showNotification('Veuillez remplir tous les champs', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = data;
            saveUser();
            showNotification('Connexion réussie!', 'success');
            closeModal('auth-modal');
            loadMyOrders();
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de la connexion', 'error');
        console.error(error);
    }
}

async function registerUser() {
    const username = document.getElementById('register-username').value.trim();
    const email = document.getElementById('register-email').value.trim();
    const password = document.getElementById('register-password').value;
    const firstname = document.getElementById('register-firstname').value.trim();
    const lastname = document.getElementById('register-lastname').value.trim();
    
    if (!username || !email || !password) {
        showNotification('Veuillez remplir les champs obligatoires', 'error');
        return;
    }
    
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        showNotification('Veuillez entrer une adresse email valide', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: username,
                email: email,
                password: password,
                first_name: firstname,
                last_name: lastname
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = {
                user_id: data.user_id,
                username: username,
                email: email,
                first_name: firstname,
                last_name: lastname
            };
            saveUser();
            showNotification('Inscription réussie! Bienvenue!', 'success');
            closeModal('auth-modal');
            loadMyOrders();
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de l\'inscription', 'error');
        console.error(error);
    }
}

function logoutUser() {
    currentUser = null;
    localStorage.removeItem('user');
    showNotification('Déconnecté avec succès', 'success');
    closeModal('auth-modal');
    document.getElementById('orders-container').innerHTML = '';
    showEmptyState();
}

function saveUser() {
    localStorage.setItem('user', JSON.stringify(currentUser));
}

function loadUser() {
    const saved = localStorage.getItem('user');
    if (saved) {
        currentUser = JSON.parse(saved);
    }
}

// ========== PANIER ==========

function loadCart() {
    const saved = localStorage.getItem('cart');
    if (saved) {
        cart = JSON.parse(saved);
        updateCartCount();
    }
}

function updateCartCount() {
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cart-count').textContent = count;
}

function goToCart() {
    window.location.href = 'index.html#panier';
}

// ========== UTILITAIRES ==========

function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function showLoader(show) {
    document.getElementById('loader').classList.toggle('active', show);
}

function showNotification(message, type = 'info') {
    const container = document.getElementById('notification-container');
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    container.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

function showEmptyState() {
    document.getElementById('empty-state').style.display = 'block';
    document.getElementById('orders-container').innerHTML = '';
}

// Fermer les modals en cliquant en dehors
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('active');
    }
});
