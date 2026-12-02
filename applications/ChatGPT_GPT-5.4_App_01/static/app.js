const state = {
    user: null,
    currentProductId: null,
};

const els = {
    catalogue: document.getElementById("catalogue"),
    productCount: document.getElementById("productCount"),
    searchInput: document.getElementById("searchInput"),
    minPrice: document.getElementById("minPrice"),
    maxPrice: document.getElementById("maxPrice"),
    searchBtn: document.getElementById("searchBtn"),
    cartItems: document.getElementById("cartItems"),
    cartSummary: document.getElementById("cartSummary"),
    promoInput: document.getElementById("promoInput"),
    promoBtn: document.getElementById("promoBtn"),
    shippingAddress: document.getElementById("shippingAddress"),
    checkoutBtn: document.getElementById("checkoutBtn"),
    orderIdInput: document.getElementById("orderIdInput"),
    orderLookupBtn: document.getElementById("orderLookupBtn"),
    orderResult: document.getElementById("orderResult"),
    commentsDialog: document.getElementById("commentsDialog"),
    dialogTitle: document.getElementById("dialogTitle"),
    commentsList: document.getElementById("commentsList"),
    commentForm: document.getElementById("commentForm"),
    commentProductId: document.getElementById("commentProductId"),
    ratingInput: document.getElementById("ratingInput"),
    commentText: document.getElementById("commentText"),
    closeDialogBtn: document.getElementById("closeDialogBtn"),
    loginForm: document.getElementById("loginForm"),
    registerForm: document.getElementById("registerForm"),
    logoutBtn: document.getElementById("logoutBtn"),
    sessionStatus: document.getElementById("sessionStatus"),
    toast: document.getElementById("toast"),
};

async function api(path, options = {}) {
    const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await response.json().catch(() => ({
        error: "Reponse serveur illisible.",
    }));
    if (!response.ok) {
        throw new Error(data.details ? `${data.error} ${data.details}` : data.error || "Une erreur est survenue.");
    }
    return data;
}

function showToast(message) {
    els.toast.textContent = message;
    els.toast.classList.remove("hidden");
    window.clearTimeout(showToast.timer);
    showToast.timer = window.setTimeout(() => {
        els.toast.classList.add("hidden");
    }, 3000);
}

function formatMoney(value) {
    return new Intl.NumberFormat("fr-CA", {
        style: "currency",
        currency: "CAD",
    }).format(value);
}

async function loadSession() {
    const data = await api("/api/session");
    state.user = data.user;
    els.sessionStatus.textContent = state.user
        ? `Connecte: ${state.user.full_name}`
        : "Invite";
    els.logoutBtn.classList.toggle("hidden", !state.user);
}

async function loadProducts() {
    const params = new URLSearchParams();
    if (els.searchInput.value.trim()) params.set("search", els.searchInput.value.trim());
    if (els.minPrice.value) params.set("min_price", els.minPrice.value);
    if (els.maxPrice.value) params.set("max_price", els.maxPrice.value);

    const products = await api(`/api/products?${params.toString()}`);
    els.productCount.textContent = `${products.length} produit(s)`;
    els.catalogue.innerHTML = products.map((product) => `
        <article class="product-card">
            <img src="${product.image_url}" alt="${product.name}">
            <div class="product-body">
                <div>
                    <h4>${product.name}</h4>
                    <p class="meta">${product.description}</p>
                </div>
                <div class="meta">Prix: ${formatMoney(product.price)} | Stock: ${product.stock}</div>
                <div class="meta">Note moyenne: ${product.rating_avg}/5 (${product.review_count} avis)</div>
                <div class="card-actions">
                    <button onclick="addToCart(${product.id})">Ajouter</button>
                    <button class="ghost" onclick="openComments(${product.id}, '${product.name.replace(/'/g, "\\'")}')">Commentaires</button>
                </div>
            </div>
        </article>
    `).join("");
}

async function loadCart() {
    const cart = await api("/api/cart");
    if (!cart.items.length) {
        els.cartItems.innerHTML = "<p class='meta'>Votre panier est vide.</p>";
    } else {
        els.cartItems.innerHTML = cart.items.map((item) => `
            <div class="cart-item">
                <strong>${item.name}</strong>
                <div class="meta">${formatMoney(item.price)} x ${item.quantity}</div>
                <div class="price-row">
                    <span>${formatMoney(item.line_total)}</span>
                    <div class="card-actions">
                        <button class="ghost" onclick="changeQuantity(${item.product_id}, ${item.quantity - 1})">-</button>
                        <button class="ghost" onclick="changeQuantity(${item.product_id}, ${item.quantity + 1})">+</button>
                        <button class="ghost" onclick="removeFromCart(${item.product_id})">Retirer</button>
                    </div>
                </div>
            </div>
        `).join("");
    }

    els.cartSummary.innerHTML = `
        <div>Sous-total: <strong>${formatMoney(cart.subtotal)}</strong></div>
        <div>Reduction: <strong>${formatMoney(cart.discount)}</strong></div>
        <div>Total: <strong>${formatMoney(cart.total)}</strong></div>
        <div class="meta">Promo active: ${cart.promo_code || "Aucune"}</div>
    `;
}

async function addToCart(productId) {
    try {
        await api("/api/cart", {
            method: "POST",
            body: JSON.stringify({ product_id: productId, quantity: 1 }),
        });
        await loadCart();
        showToast("Produit ajoute au panier.");
    } catch (error) {
        showToast(error.message);
    }
}

async function changeQuantity(productId, quantity) {
    try {
        await api(`/api/cart/${productId}`, {
            method: "PUT",
            body: JSON.stringify({ quantity }),
        });
        await loadCart();
    } catch (error) {
        showToast(error.message);
    }
}

async function removeFromCart(productId) {
    try {
        await api(`/api/cart/${productId}`, { method: "DELETE" });
        await loadCart();
    } catch (error) {
        showToast(error.message);
    }
}

async function applyPromo() {
    try {
        await api("/api/cart/promo", {
            method: "POST",
            body: JSON.stringify({ promo_code: els.promoInput.value }),
        });
        await loadCart();
        showToast("Code promo applique.");
    } catch (error) {
        showToast(error.message);
    }
}

async function checkout() {
    try {
        const data = await api("/api/checkout", {
            method: "POST",
            body: JSON.stringify({ shipping_address: els.shippingAddress.value }),
        });
        await loadCart();
        await loadProducts();
        showToast(`Commande confirmee. ID: ${data.order_id}`);
    } catch (error) {
        showToast(error.message);
    }
}

async function lookupOrder() {
    const orderId = els.orderIdInput.value;
    if (!orderId) {
        showToast("Entrez un ID de commande.");
        return;
    }

    try {
        const order = await api(`/api/orders/${orderId}`);
        els.orderResult.innerHTML = `
            <div class="order-card">
                <strong>Commande #${order.id}</strong>
                <div class="meta">${order.created_at} | ${order.full_name} (${order.email})</div>
                <div class="meta">Adresse: ${order.shipping_address}</div>
                <div class="meta">Promo: ${order.promo_code || "Aucune"} | Reduction: ${formatMoney(order.discount_amount)}</div>
                <div>${order.items.map((item) => `${item.name} x${item.quantity} (${formatMoney(item.line_total)})`).join("<br>")}</div>
                <div><strong>Total: ${formatMoney(order.total_amount)}</strong></div>
            </div>
        `;
    } catch (error) {
        els.orderResult.innerHTML = "";
        showToast(error.message);
    }
}

async function openComments(productId, productName) {
    state.currentProductId = productId;
    els.commentProductId.value = productId;
    els.dialogTitle.textContent = `Commentaires - ${productName}`;

    try {
        const comments = await api(`/api/products/${productId}/comments`);
        els.commentsList.innerHTML = comments.length
            ? comments.map((comment) => `
                <div class="comment-card">
                    <strong>${comment.full_name}</strong>
                    <div class="meta">Note: ${comment.rating}/5 | ${comment.created_at}</div>
                    <p>${comment.comment_text}</p>
                </div>
            `).join("")
            : "<p class='meta'>Aucun commentaire pour ce produit.</p>";
        els.commentsDialog.showModal();
    } catch (error) {
        showToast(error.message);
    }
}

async function submitComment(event) {
    event.preventDefault();
    try {
        await api(`/api/products/${els.commentProductId.value}/comments`, {
            method: "POST",
            body: JSON.stringify({
                rating: Number(els.ratingInput.value),
                comment_text: els.commentText.value,
            }),
        });
        els.commentForm.reset();
        await openComments(state.currentProductId, els.dialogTitle.textContent.replace("Commentaires - ", ""));
        await loadProducts();
        showToast("Commentaire publie.");
    } catch (error) {
        showToast(error.message);
    }
}

async function handleAuth(event, path) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const payload = Object.fromEntries(formData.entries());
    try {
        await api(path, {
            method: "POST",
            body: JSON.stringify(payload),
        });
        await loadSession();
        showToast("Authentification reussie.");
    } catch (error) {
        showToast(error.message);
    }
}

async function logout() {
    await api("/api/logout", { method: "POST" });
    await loadSession();
    showToast("Session fermee.");
}

function setupTabs() {
    document.querySelectorAll(".tab").forEach((tab) => {
        tab.addEventListener("click", () => {
            document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
            tab.classList.add("active");
            const isLogin = tab.dataset.tab === "login";
            els.loginForm.classList.toggle("hidden", !isLogin);
            els.registerForm.classList.toggle("hidden", isLogin);
        });
    });
}

els.searchBtn.addEventListener("click", loadProducts);
els.promoBtn.addEventListener("click", applyPromo);
els.checkoutBtn.addEventListener("click", checkout);
els.orderLookupBtn.addEventListener("click", lookupOrder);
els.commentForm.addEventListener("submit", submitComment);
els.loginForm.addEventListener("submit", (event) => handleAuth(event, "/api/login"));
els.registerForm.addEventListener("submit", (event) => handleAuth(event, "/api/register"));
els.logoutBtn.addEventListener("click", logout);
els.closeDialogBtn.addEventListener("click", () => els.commentsDialog.close());

setupTabs();
async function bootstrap() {
    try {
        await loadSession();
        await loadProducts();
        await loadCart();
    } catch (error) {
        els.catalogue.innerHTML = `
            <div class="order-card">
                <strong>Base de donnees indisponible</strong>
                <p class="meta">${error.message}</p>
            </div>
        `;
        els.cartItems.innerHTML = "<p class='meta'>Le panier sera disponible apres connexion a MySQL.</p>";
        showToast(error.message);
    }
}

bootstrap();

window.addToCart = addToCart;
window.changeQuantity = changeQuantity;
window.removeFromCart = removeFromCart;
window.openComments = openComments;
