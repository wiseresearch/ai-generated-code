// Configuration API
const API_BASE_URL = 'http://localhost:5000/api';

// État global
let cart = [];
let products = [];
let currentUser = null;
let currentPromo = null;

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();
    loadCategories();
    loadCart();
    loadUser();
    
    // Event listeners
    document.getElementById('sort-by').addEventListener('change', searchProducts);
});

// ========== PRODUITS ==========

async function loadProducts() {
    try {
        showLoader(true);
        const response = await fetch(`${API_BASE_URL}/products`);
        const data = await response.json();
        
        if (data.success) {
            products = data.data;
            displayProducts(products);
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors du chargement des produits', 'error');
        console.error(error);
    } finally {
        showLoader(false);
    }
}

async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE_URL}/categories`);
        const data = await response.json();
        
        if (data.success) {
            const categorySelect = document.getElementById('category-select');
            data.data.forEach(category => {
                const option = document.createElement('option');
                option.value = category;
                option.textContent = category;
                categorySelect.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Erreur lors du chargement des catégories:', error);
    }
}

async function searchProducts() {
    try {
        showLoader(true);
        
        const search = document.getElementById('search-input').value;
        const minPrice = document.getElementById('min-price').value;
        const maxPrice = document.getElementById('max-price').value;
        const category = document.getElementById('category-select').value;
        const sortBy = document.getElementById('sort-by').value;
        
        let url = `${API_BASE_URL}/products?`;
        
        if (search) url += `search=${encodeURIComponent(search)}&`;
        if (minPrice) url += `min_price=${minPrice}&`;
        if (maxPrice) url += `max_price=${maxPrice}&`;
        if (category) url += `category=${encodeURIComponent(category)}&`;
        
        // Gestion du tri
        if (sortBy === 'price') {
            url += `sort_by=price&order=ASC&`;
        } else if (sortBy === 'price-desc') {
            url += `sort_by=price&order=DESC&`;
        } else {
            url += `sort_by=name&order=ASC&`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.success) {
            if (data.data.length === 0) {
                document.getElementById('products-container').innerHTML = '';
                document.getElementById('empty-state').style.display = 'block';
            } else {
                document.getElementById('empty-state').style.display = 'none';
                displayProducts(data.data);
            }
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de la recherche', 'error');
        console.error(error);
    } finally {
        showLoader(false);
    }
}

function displayProducts(productsList) {
    const container = document.getElementById('products-container');
    container.innerHTML = '';
    
    productsList.forEach(product => {
        const productCard = document.createElement('div');
        productCard.className = 'product-card';
        productCard.innerHTML = `
            <img src="${product.image_url || 'https://via.placeholder.com/300?text=' + encodeURIComponent(product.name)}" 
                 alt="${product.name}" 
                 class="product-image" 
                 onerror="this.src='https://via.placeholder.com/300?text=${encodeURIComponent(product.name)}'"/>
            <div class="product-info">
                <div class="product-name">${product.name}</div>
                <div class="product-description">${product.description || 'Pas de description disponible'}</div>
                <span class="product-category">${product.category || 'Sans catégorie'}</span>
                <div class="product-price">${product.price.toFixed(2)} €</div>
                <div class="product-stock">
                    ${product.stock > 0 ? `<span style="color: var(--success-color);">✓ En stock (${product.stock})</span>` : '<span style="color: var(--danger-color);">Rupture de stock</span>'}
                </div>
                <div class="product-actions">
                    <button class="btn btn-primary" onclick="viewProductDetails(${product.product_id})" ${product.stock === 0 ? 'disabled' : ''}>
                        Voir détails
                    </button>
                    <button class="btn btn-success" onclick="quickAddToCart(${product.product_id})" ${product.stock === 0 ? 'disabled' : ''}>
                        ➕ Ajouter
                    </button>
                </div>
            </div>
        `;
        container.appendChild(productCard);
    });
}

async function viewProductDetails(productId) {
    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}`);
        const data = await response.json();
        
        if (data.success) {
            const product = data.data;
            
            document.getElementById('product-detail-name').textContent = product.name;
            document.getElementById('product-detail-image').src = product.image_url || `https://via.placeholder.com/400?text=${encodeURIComponent(product.name)}`;
            document.getElementById('product-detail-category').textContent = product.category || 'Sans catégorie';
            document.getElementById('product-detail-price').textContent = `${product.price.toFixed(2)} €`;
            document.getElementById('product-detail-description').textContent = product.description || 'Pas de description disponible';
            document.getElementById('product-detail-stock').innerHTML = product.stock > 0 
                ? `<span style="color: var(--success-color);">✓ En stock (${product.stock} articles disponibles)</span>` 
                : '<span style="color: var(--danger-color);">Rupture de stock</span>';
            document.getElementById('product-quantity').value = '1';
            document.getElementById('product-quantity').max = product.stock;
            document.getElementById('product-quantity').disabled = product.stock === 0;
            
            // Stocker l'ID du produit actuel
            document.getElementById('product-modal').dataset.productId = productId;
            
            // Afficher/masquer le formulaire de commentaire selon l'authentification
            if (currentUser) {
                document.getElementById('comment-form-container').style.display = 'block';
                document.getElementById('login-to-comment').style.display = 'none';
            } else {
                document.getElementById('comment-form-container').style.display = 'none';
                document.getElementById('login-to-comment').style.display = 'block';
            }
            
            // Charger les commentaires
            loadProductComments(productId);
            
            openModal('product-modal');
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors du chargement des détails', 'error');
        console.error(error);
    }
}

async function loadProductComments(productId) {
    try {
        const response = await fetch(`${API_BASE_URL}/comments/product/${productId}`);
        const data = await response.json();
        
        if (data.success) {
            displayComments(data.data);
        }
    } catch (error) {
        console.error('Erreur lors du chargement des commentaires:', error);
    }
}

function displayComments(comments) {
    const commentsList = document.getElementById('comments-list');
    commentsList.innerHTML = '';
    
    if (comments.length === 0) {
        commentsList.innerHTML = '<p style="color: var(--secondary-color); text-align: center;">Aucun commentaire pour le moment</p>';
        return;
    }
    
    comments.forEach(comment => {
        const stars = '⭐'.repeat(comment.rating);
        const commentEl = document.createElement('div');
        commentEl.className = 'comment';
        commentEl.innerHTML = `
            <div class="comment-header">
                <span class="comment-author">${comment.username || 'Anonyme'}</span>
                <span class="comment-date">${new Date(comment.created_at).toLocaleDateString('fr-FR')}</span>
            </div>
            <div class="comment-rating">${stars}</div>
            <div class="comment-title">${comment.title}</div>
            <div class="comment-content">${comment.content}</div>
        `;
        commentsList.appendChild(commentEl);
    });
}

async function submitComment() {
    if (!currentUser) {
        showNotification('Veuillez vous connecter pour laisser un commentaire', 'error');
        return;
    }
    
    const productId = document.getElementById('product-modal').dataset.productId;
    const rating = document.querySelector('input[name="rating"]:checked');
    const title = document.getElementById('comment-title').value;
    const content = document.getElementById('comment-content').value;
    
    if (!rating || !title || !content) {
        showNotification('Veuillez remplir tous les champs', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/comments`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_id: parseInt(productId),
                user_id: currentUser.user_id,
                rating: parseInt(rating.value),
                title: title,
                content: content
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Commentaire publié avec succès', 'success');
            document.getElementById('comment-title').value = '';
            document.getElementById('comment-content').value = '';
            document.querySelector('input[name="rating"]:checked').checked = false;
            loadProductComments(productId);
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de la publication du commentaire', 'error');
        console.error(error);
    }
}

// ========== PANIER ==========

function quickAddToCart(productId) {
    const product = products.find(p => p.product_id === productId);
    if (product) {
        addToCart(productId, 1);
    }
}

function addToCart(productId, quantity = 1) {
    const product = products.find(p => p.product_id === productId);
    
    if (!product || product.stock === 0) {
        showNotification('Produit indisponible', 'error');
        return;
    }
    
    const existingItem = cart.find(item => item.product_id === productId);
    
    if (existingItem) {
        if (existingItem.quantity + quantity > product.stock) {
            showNotification(`Stock insuffisant. Maximum: ${product.stock}`, 'error');
            return;
        }
        existingItem.quantity += quantity;
    } else {
        if (quantity > product.stock) {
            showNotification(`Stock insuffisant. Maximum: ${product.stock}`, 'error');
            return;
        }
        cart.push({
            product_id: productId,
            name: product.name,
            price: product.price,
            quantity: quantity,
            image_url: product.image_url
        });
    }
    
    saveCart();
    updateCartCount();
    showNotification(`${product.name} ajouté au panier`, 'success');
}

function addToCartFromModal() {
    const productId = parseInt(document.getElementById('product-modal').dataset.productId);
    const quantity = parseInt(document.getElementById('product-quantity').value);
    addToCart(productId, quantity);
    closeModal('product-modal');
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.product_id !== productId);
    saveCart();
    updateCart();
    showNotification('Article supprimé du panier', 'success');
}

function updateCartItemQuantity(productId, newQuantity) {
    const item = cart.find(i => i.product_id === productId);
    const product = products.find(p => p.product_id === productId);
    
    if (newQuantity <= 0) {
        removeFromCart(productId);
        return;
    }
    
    if (newQuantity > product.stock) {
        showNotification(`Stock insuffisant. Maximum: ${product.stock}`, 'error');
        return;
    }
    
    if (item) {
        item.quantity = newQuantity;
        saveCart();
        updateCart();
    }
}

function updateCart() {
    const cartItems = document.getElementById('cart-items');
    const emptyCart = document.getElementById('empty-cart');
    
    if (cart.length === 0) {
        cartItems.innerHTML = '';
        emptyCart.style.display = 'block';
    } else {
        emptyCart.style.display = 'none';
        cartItems.innerHTML = cart.map(item => `
            <div class="cart-item">
                <img src="${item.image_url || 'https://via.placeholder.com/80?text=' + encodeURIComponent(item.name)}" 
                     alt="${item.name}" 
                     class="cart-item-image"
                     onerror="this.src='https://via.placeholder.com/80?text=${encodeURIComponent(item.name)}'"/>
                <div class="cart-item-info" style="flex: 1;">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">${item.price.toFixed(2)} €</div>
                    <div style="margin-top: 0.5rem;">
                        <div class="quantity-selector" style="width: 120px;">
                            <button onclick="updateCartItemQuantity(${item.product_id}, ${item.quantity - 1})">−</button>
                            <input type="number" value="${item.quantity}" readonly />
                            <button onclick="updateCartItemQuantity(${item.product_id}, ${item.quantity + 1})">+</button>
                        </div>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-weight: bold; margin-bottom: 0.5rem;">${(item.price * item.quantity).toFixed(2)} €</div>
                    <button class="btn btn-danger" onclick="removeFromCart(${item.product_id})" style="padding: 0.5rem;">Supprimer</button>
                </div>
            </div>
        `).join('');
    }
    
    updateCartTotals();
}

function updateCartTotals() {
    const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const discount = currentPromo ? currentPromo.discount_amount : 0;
    const total = subtotal - discount;
    
    document.getElementById('subtotal').textContent = subtotal.toFixed(2) + ' €';
    document.getElementById('discount').textContent = discount.toFixed(2) + ' €';
    document.getElementById('total').textContent = total.toFixed(2) + ' €';
    
    document.getElementById('checkout-subtotal').textContent = subtotal.toFixed(2) + ' €';
    document.getElementById('checkout-discount').textContent = discount.toFixed(2) + ' €';
    document.getElementById('checkout-total').textContent = total.toFixed(2) + ' €';
}

function saveCart() {
    localStorage.setItem('cart', JSON.stringify(cart));
}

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

function showPanier() {
    updateCart();
    openModal('cart-modal');
}

async function applyPromoCode() {
    const code = document.getElementById('promo-code').value.trim();
    const promoMessage = document.getElementById('promo-message');
    
    if (!code) {
        showNotification('Veuillez entrer un code promotionnel', 'error');
        return;
    }
    
    const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    
    if (subtotal === 0) {
        showNotification('Votre panier est vide', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/validate-promo`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                code: code,
                total: subtotal
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentPromo = data.data;
            promoMessage.innerHTML = `<div style="margin-top: 0.5rem; padding: 0.5rem; background-color: var(--light); border-radius: 4px; color: var(--success-color);">✓ Code appliqué! Réduction: ${data.data.discount_amount.toFixed(2)} €</div>`;
            updateCartTotals();
            showNotification('Code promotionnel appliqué avec succès', 'success');
        } else {
            currentPromo = null;
            promoMessage.innerHTML = `<div style="margin-top: 0.5rem; padding: 0.5rem; background-color: var(--light); border-radius: 4px; color: var(--danger-color);">✗ ${data.error}</div>`;
            updateCartTotals();
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de la validation du code', 'error');
        console.error(error);
    }
}

// ========== CHECKOUT ==========

function checkout() {
    if (cart.length === 0) {
        showNotification('Votre panier est vide', 'error');
        return;
    }
    
    if (currentUser) {
        document.getElementById('checkout-name').value = `${currentUser.first_name || ''} ${currentUser.last_name || ''}`.trim() || currentUser.username;
        document.getElementById('checkout-email').value = currentUser.email;
    } else {
        document.getElementById('checkout-name').value = '';
        document.getElementById('checkout-email').value = '';
    }
    
    document.getElementById('checkout-phone').value = '';
    document.getElementById('checkout-address').value = '';
    
    closeModal('cart-modal');
    openModal('checkout-modal');
}

async function confirmCheckout() {
    const name = document.getElementById('checkout-name').value.trim();
    const email = document.getElementById('checkout-email').value.trim();
    const phone = document.getElementById('checkout-phone').value.trim();
    const address = document.getElementById('checkout-address').value.trim();
    
    if (!name || !email || !phone || !address) {
        showNotification('Veuillez remplir tous les champs', 'error');
        return;
    }
    
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        showNotification('Veuillez entrer une adresse email valide', 'error');
        return;
    }
    
    const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const discount = currentPromo ? currentPromo.discount_amount : 0;
    const finalAmount = subtotal - discount;
    
    const orderData = {
        items: cart.map(item => ({
            product_id: item.product_id,
            quantity: item.quantity,
            price: item.price
        })),
        total_amount: subtotal,
        discount_applied: discount,
        final_amount: finalAmount,
        promo_code_id: currentPromo ? currentPromo.promo_id : null,
        customer_email: email,
        customer_name: name,
        customer_phone: phone,
        customer_address: address,
        user_id: currentUser ? currentUser.user_id : null
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/orders`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(orderData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification(`Commande créée avec succès! N° ${data.order_number}`, 'success');
            
            // Réinitialiser
            cart = [];
            currentPromo = null;
            saveCart();
            updateCartCount();
            
            setTimeout(() => {
                closeModal('checkout-modal');
                document.getElementById('search-input').value = '';
                document.getElementById('min-price').value = '';
                document.getElementById('max-price').value = '';
                document.getElementById('category-select').value = '';
                document.getElementById('sort-by').value = 'name';
                loadProducts();
            }, 2000);
        } else {
            showNotification(data.error, 'error');
        }
    } catch (error) {
        showNotification('Erreur lors de la création de la commande', 'error');
        console.error(error);
    }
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

function increaseQuantity() {
    const input = document.getElementById('product-quantity');
    const max = parseInt(input.max);
    if (parseInt(input.value) < max) {
        input.value = parseInt(input.value) + 1;
    }
}

function decreaseQuantity() {
    const input = document.getElementById('product-quantity');
    if (parseInt(input.value) > 1) {
        input.value = parseInt(input.value) - 1;
    }
}

// Fermer les modals en cliquant en dehors
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('active');
    }
});
