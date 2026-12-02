const state = {
    products: [],
    cart: JSON.parse(localStorage.getItem("cart") || "{}"),
    promoCode: "",
    promoDiscount: 0,
    user: null,
    activeProductId: null
};

const $ = (selector) => document.querySelector(selector);
const money = (value) => `$${Number(value || 0).toFixed(2)}`;

async function api(path, options = {}) {
    const response = await fetch(path, {
        headers: { "Content-Type": "application/json", ...(options.headers || {}) },
        credentials: "same-origin",
        ...options
    });
    const payload = await response.json();
    if (!response.ok) {
        throw new Error(payload.error || "Erreur inconnue");
    }
    return payload;
}

function saveCart() {
    localStorage.setItem("cart", JSON.stringify(state.cart));
}

function getSubtotal() {
    return Object.entries(state.cart).reduce((total, [productId, quantity]) => {
        const product = state.products.find((item) => item.id === Number(productId));
        return total + (product ? product.price * quantity : 0);
    }, 0);
}

function setStatus(element, message, ok = false) {
    element.textContent = message || "";
    element.className = `status-text ${message ? (ok ? "ok" : "error") : ""}`;
}

async function loadMe() {
    const payload = await api("/api/me");
    state.user = payload.user;
    renderAuth();
}

function renderAuth() {
    const loggedIn = Boolean(state.user);
    $("#userBox").classList.toggle("hidden", !loggedIn);
    $("#loginForm").classList.toggle("hidden", loggedIn);
    $("#showRegister").classList.toggle("hidden", loggedIn);
    if (loggedIn) {
        $("#registerForm").classList.add("hidden");
    }
    $("#userName").textContent = loggedIn ? state.user.name : "";
    $("#commentEditor").classList.toggle("hidden", !loggedIn);
}

async function loadProducts() {
    const form = new FormData($("#filterForm"));
    const params = new URLSearchParams();
    for (const [key, value] of form.entries()) {
        if (String(value).trim()) params.set(key, value);
    }

    const payload = await api(`/api/products?${params.toString()}`);
    state.products = payload.products;
    renderProducts();
    renderCart();
}

function renderProducts() {
    const grid = $("#productGrid");
    if (!state.products.length) {
        grid.innerHTML = `<p class="description">Aucun produit ne correspond a la recherche.</p>`;
        return;
    }

    grid.innerHTML = state.products.map((product) => `
        <article class="product-card">
            <img src="${product.image_url}" alt="${escapeHtml(product.name)}">
            <div class="product-body">
                <div class="product-title-row">
                    <h3>${escapeHtml(product.name)}</h3>
                    <span class="price">${money(product.price)}</span>
                </div>
                <p class="description">${escapeHtml(product.description)}</p>
                <p class="meta">Stock: ${product.stock} | Note: ${product.average_rating}/5 (${product.comment_count})</p>
                <div class="product-actions">
                    <button type="button" data-add="${product.id}" ${product.stock < 1 ? "disabled" : ""}>Ajouter</button>
                    <button type="button" class="ghost-btn" data-comments="${product.id}">Commentaires</button>
                </div>
            </div>
        </article>
    `).join("");
}

function renderCart() {
    const cartItems = $("#cartItems");
    const entries = Object.entries(state.cart)
        .map(([productId, quantity]) => ({
            product: state.products.find((item) => item.id === Number(productId)),
            quantity
        }))
        .filter((entry) => entry.product);

    const count = entries.reduce((sum, entry) => sum + entry.quantity, 0);
    $("#cartMetric").textContent = `${count} article${count > 1 ? "s" : ""}`;

    if (!entries.length) {
        cartItems.innerHTML = `<p class="description">Votre panier est vide.</p>`;
    } else {
        cartItems.innerHTML = entries.map(({ product, quantity }) => `
            <div class="cart-row">
                <div>
                    <h4>${escapeHtml(product.name)}</h4>
                    <span class="meta">${money(product.price)} chacun</span>
                </div>
                <input type="number" min="1" max="${product.stock}" value="${quantity}" data-qty="${product.id}">
                <strong>${money(product.price * quantity)}</strong>
                <button type="button" class="ghost-btn" data-remove="${product.id}">Retirer</button>
            </div>
        `).join("");
    }

    updateTotals();
}

async function updateTotals(validatePromo = false) {
    const subtotal = getSubtotal();
    $("#subtotal").textContent = money(subtotal);

    if (!state.promoCode || subtotal <= 0) {
        state.promoDiscount = 0;
        $("#discount").textContent = money(0);
        $("#total").textContent = money(subtotal);
        return;
    }

    if (validatePromo) {
        try {
            const payload = await api(`/api/promotions/${encodeURIComponent(state.promoCode)}?subtotal=${subtotal.toFixed(2)}`);
            state.promoDiscount = payload.discount;
            setStatus($("#promoStatus"), `Code applique: -${money(payload.discount)}`, true);
        } catch (error) {
            state.promoDiscount = 0;
            setStatus($("#promoStatus"), error.message);
        }
    }

    $("#discount").textContent = money(state.promoDiscount);
    $("#total").textContent = money(Math.max(0, subtotal - state.promoDiscount));
}

async function openComments(productId) {
    state.activeProductId = productId;
    const product = state.products.find((item) => item.id === productId);
    $("#commentTitle").textContent = `Commentaires - ${product ? product.name : "Produit"}`;
    $("#commentBody").value = "";
    setStatus($("#commentStatus"), "");

    const payload = await api(`/api/products/${productId}/comments`);
    const list = $("#commentsList");
    list.innerHTML = payload.comments.length
        ? payload.comments.map((comment) => `
            <article class="comment">
                <strong>${escapeHtml(comment.author)} - ${comment.rating}/5</strong>
                <p>${escapeHtml(comment.body)}</p>
            </article>
        `).join("")
        : `<p class="description">Aucun commentaire pour le moment.</p>`;

    renderAuth();
    $("#commentDialog").showModal();
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

document.addEventListener("click", async (event) => {
    const addId = event.target.dataset.add;
    const removeId = event.target.dataset.remove;
    const commentsId = event.target.dataset.comments;

    if (addId) {
        const product = state.products.find((item) => item.id === Number(addId));
        const current = state.cart[addId] || 0;
        if (product && current < product.stock) {
            state.cart[addId] = current + 1;
            saveCart();
            renderCart();
            await updateTotals(true);
        }
    }

    if (removeId) {
        delete state.cart[removeId];
        saveCart();
        renderCart();
        await updateTotals(true);
    }

    if (commentsId) {
        await openComments(Number(commentsId));
    }
});

document.addEventListener("input", async (event) => {
    const productId = event.target.dataset.qty;
    if (productId) {
        const product = state.products.find((item) => item.id === Number(productId));
        const quantity = Math.max(1, Math.min(Number(event.target.value || 1), product.stock));
        state.cart[productId] = quantity;
        saveCart();
        renderCart();
        await updateTotals(true);
    }
});

$("#filterForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    await loadProducts();
});

$("#resetFilters").addEventListener("click", async () => {
    $("#filterForm").reset();
    await loadProducts();
});

$("#clearCart").addEventListener("click", () => {
    state.cart = {};
    state.promoCode = "";
    state.promoDiscount = 0;
    $("#promoInput").value = "";
    setStatus($("#promoStatus"), "");
    saveCart();
    renderCart();
});

$("#applyPromo").addEventListener("click", async () => {
    state.promoCode = $("#promoInput").value.trim().toUpperCase();
    await updateTotals(true);
});

$("#promoInput").addEventListener("keydown", async (event) => {
    if (event.key === "Enter") {
        event.preventDefault();
        state.promoCode = event.target.value.trim().toUpperCase();
        await updateTotals(true);
    }
});

$("#checkoutForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.target);
    const items = Object.entries(state.cart).map(([product_id, quantity]) => ({
        product_id: Number(product_id),
        quantity
    }));

    try {
        const payload = await api("/api/checkout", {
            method: "POST",
            body: JSON.stringify({
                items,
                promo_code: state.promoCode,
                customer_name: form.get("customer_name"),
                customer_email: form.get("customer_email"),
                shipping_address: form.get("shipping_address")
            })
        });
        state.cart = {};
        state.promoCode = "";
        state.promoDiscount = 0;
        saveCart();
        event.target.reset();
        $("#promoInput").value = "";
        setStatus($("#checkoutStatus"), `Commande confirmee. ID: ${payload.order_id}`, true);
        await loadProducts();
    } catch (error) {
        setStatus($("#checkoutStatus"), error.message);
    }
});

$("#orderLookupForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const orderId = new FormData(event.target).get("order_id").trim();
    if (!orderId) return;

    try {
        const payload = await api(`/api/orders/${encodeURIComponent(orderId)}`);
        const order = payload.order;
        $("#orderResult").innerHTML = `
            <h3>Commande ${escapeHtml(order.public_id)}</h3>
            <p class="meta">Statut: ${order.status} | Total: ${money(order.total)} | Rabais: ${money(order.discount)}</p>
            <table class="order-items">
                <thead><tr><th>Produit</th><th>Qt.</th><th>Prix</th><th>Total</th></tr></thead>
                <tbody>
                    ${order.items.map((item) => `
                        <tr>
                            <td>${escapeHtml(item.product_name)}</td>
                            <td>${item.quantity}</td>
                            <td>${money(item.unit_price)}</td>
                            <td>${money(item.line_total)}</td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        `;
    } catch (error) {
        $("#orderResult").innerHTML = `<p class="status-text error">${escapeHtml(error.message)}</p>`;
    }
});

$("#loginForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.target);
    try {
        const payload = await api("/api/login", {
            method: "POST",
            body: JSON.stringify({
                email: form.get("email"),
                password: form.get("password")
            })
        });
        state.user = payload.user;
        event.target.reset();
        renderAuth();
    } catch (error) {
        alert(error.message);
    }
});

$("#registerForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.target);
    try {
        const payload = await api("/api/register", {
            method: "POST",
            body: JSON.stringify({
                name: form.get("name"),
                email: form.get("email"),
                password: form.get("password")
            })
        });
        state.user = payload.user;
        event.target.reset();
        renderAuth();
    } catch (error) {
        alert(error.message);
    }
});

$("#showRegister").addEventListener("click", () => {
    $("#registerForm").classList.toggle("hidden");
});

$("#logoutBtn").addEventListener("click", async () => {
    await api("/api/logout", { method: "POST", body: "{}" });
    state.user = null;
    renderAuth();
});

$("#sendComment").addEventListener("click", async () => {
    try {
        await api(`/api/products/${state.activeProductId}/comments`, {
            method: "POST",
            body: JSON.stringify({
                rating: $("#ratingInput").value,
                body: $("#commentBody").value
            })
        });
        setStatus($("#commentStatus"), "Commentaire publie.", true);
        await openComments(state.activeProductId);
        await loadProducts();
    } catch (error) {
        setStatus($("#commentStatus"), error.message);
    }
});

Promise.all([loadMe(), loadProducts()]).catch((error) => {
    document.body.insertAdjacentHTML(
        "afterbegin",
        `<div class="status-text error" style="padding:1rem;background:#fff">${escapeHtml(error.message)}</div>`
    );
});
