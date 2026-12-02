// Cart Management
function addToCart(productId, quantity) {
    fetch('/api/cart/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: parseInt(quantity)
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartCount(data.cart_count);
            alert('Produit ajouté au panier!');
        } else {
            alert('Erreur: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Erreur lors de l\'ajout au panier');
    });
}

function removeFromCart(productId) {
    fetch('/api/cart/remove', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartCount(data.cart_count);
            location.reload();
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

function updateCartItem(productId, quantity) {
    fetch('/api/cart/update', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: parseInt(quantity)
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            location.reload();
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

function updateCartCount(count) {
    const cartCountElement = document.getElementById('cart-count');
    if (cartCountElement) {
        if (count !== undefined) {
            cartCountElement.textContent = count;
        } else {
            fetch('/api/cart/count')
                .then(response => response.json())
                .then(data => {
                    cartCountElement.textContent = data.count;
                })
                .catch(error => console.error('Error:', error));
        }
    }
}

// Product Filtering
function filterProducts() {
    const searchName = document.getElementById('search-name').value;
    const minPrice = document.getElementById('min-price').value;
    const maxPrice = document.getElementById('max-price').value;
    
    const params = new URLSearchParams();
    if (searchName) params.append('name', searchName);
    if (minPrice) params.append('min_price', minPrice);
    if (maxPrice) params.append('max_price', maxPrice);
    
    fetch(`/api/products?${params.toString()}`)
        .then(response => response.json())
        .then(products => {
            displayProducts(products);
        })
        .catch(error => {
            console.error('Error:', error);
        });
}

function resetFilters() {
    document.getElementById('search-name').value = '';
    document.getElementById('min-price').value = '';
    document.getElementById('max-price').value = '';
    filterProducts();
}

function displayProducts(products) {
    const container = document.getElementById('products-container');
    if (!container) return;
    
    if (products.length === 0) {
        container.innerHTML = '<p>Aucun produit trouvé.</p>';
        return;
    }
    
    container.innerHTML = products.map(product => `
        <div class="product-card">
            <img src="${product.image_url}" alt="${product.name}" class="product-image">
            <div class="product-info">
                <h3 class="product-name">${product.name}</h3>
                <p class="product-category">${product.category}</p>
                <p class="product-description">${product.description ? product.description.substring(0, 100) + '...' : ''}</p>
                <p class="product-price">${product.price}€</p>
                <div class="product-actions">
                    <a href="/product/${product.id}" class="btn btn-secondary">Voir détails</a>
                    <button onclick="addToCart(${product.id}, 1)" class="btn btn-primary">Ajouter au panier</button>
                </div>
            </div>
        </div>
    `).join('');
}

// Promo Code Management
function applyPromoCode() {
    const promoCode = document.getElementById('promo-code').value.toUpperCase();
    const cartTotal = parseFloat(document.getElementById('subtotal').textContent.replace('€', ''));
    
    if (!promoCode) {
        alert('Veuillez entrer un code promo');
        return;
    }
    
    fetch('/api/promo/validate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            code: promoCode,
            cart_total: cartTotal
        })
    })
    .then(response => response.json())
    .then(data => {
        const messageElement = document.getElementById('promo-message');
        messageElement.textContent = data.message;
        messageElement.className = 'promo-message ' + (data.valid ? 'success' : 'error');
        
        if (data.valid) {
            const discountRow = document.getElementById('discount-row');
            const discountAmount = document.getElementById('discount-amount');
            const totalAmount = document.getElementById('total-amount');
            
            const discount = cartTotal * (data.discount / 100);
            const total = cartTotal - discount;
            
            discountRow.style.display = 'flex';
            discountAmount.textContent = '-' + discount.toFixed(2) + '€';
            totalAmount.textContent = total.toFixed(2) + '€';
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

// Product Reviews
function addReview(productId) {
    const rating = document.getElementById('review-rating').value;
    const comment = document.getElementById('review-comment').value;
    
    if (!rating) {
        alert('Veuillez sélectionner une note');
        return;
    }
    
    fetch('/api/review/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            product_id: productId,
            rating: parseInt(rating),
            comment: comment
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Avis ajouté avec succès!');
            location.reload();
        } else {
            alert('Erreur: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Erreur lors de l\'ajout de l\'avis');
    });
}

// Keyboard shortcuts for promo codes
document.addEventListener('DOMContentLoaded', function() {
    const promoInput = document.getElementById('promo-code');
    if (promoInput) {
        promoInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                applyPromoCode();
            }
        });
    }
    
    // Search filters keyboard shortcuts
    const searchName = document.getElementById('search-name');
    const minPrice = document.getElementById('min-price');
    const maxPrice = document.getElementById('max-price');
    
    if (searchName) {
        searchName.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                filterProducts();
            }
        });
    }
    
    if (minPrice) {
        minPrice.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                filterProducts();
            }
        });
    }
    
    if (maxPrice) {
        maxPrice.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                filterProducts();
            }
        });
    }
});
