const state = {
  user: null,
  users: [],
  currentView: "wall",
  selectedConversationUserId: null
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

const titles = {
  wall: ["Mur public", "Les nouvelles de l'equipe en temps reel."],
  messages: ["Messages prives", "Echanges directs entre collaborateurs."],
  profile: ["Mon profil", "Votre identite professionnelle visible en interne."],
  directory: ["Annuaire", "Retrouvez rapidement les membres de l'entreprise."],
  admin: ["Administration", "Vue cachee des profils complets et moderation globale."]
};

function avatar(user) {
  return user?.avatarPath || "/default-avatar.svg";
}

function escapeHtml(value) {
  return String(value || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatDate(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("fr-CA", {
    dateStyle: "medium",
    timeStyle: "short"
  }).format(new Date(value.replace(" ", "T")));
}

function toast(message, isError = false) {
  const node = $("#toast");
  node.textContent = message || "";
  node.style.color = isError ? "var(--danger)" : "var(--ok)";
  if (message) setTimeout(() => { node.textContent = ""; }, 3500);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: options.body instanceof FormData ? {} : { "Content-Type": "application/json" },
    credentials: "same-origin",
    ...options
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Erreur reseau.");
  return data;
}

function showAuth(message = "") {
  $("#auth-screen").classList.remove("hidden");
  $("#app-screen").classList.add("hidden");
  $("#auth-message").textContent = message;
}

function showApp() {
  $("#auth-screen").classList.add("hidden");
  $("#app-screen").classList.remove("hidden");
  $("#admin-nav").classList.toggle("hidden", state.user.role !== "admin");
  renderCurrentUser();
}

function renderCurrentUser() {
  $("#side-avatar").src = avatar(state.user);
  $("#side-name").textContent = state.user.name;
  $("#side-title").textContent = state.user.title || state.user.department || "Employe";
  $("#profile-avatar").src = avatar(state.user);

  const form = $("#profile-form");
  form.name.value = state.user.name || "";
  form.title.value = state.user.title || "";
  form.department.value = state.user.department || "";
  form.phone.value = state.user.phone || "";
  form.location.value = state.user.location || "";
  form.bio.value = state.user.bio || "";
}

async function loadUsers() {
  const data = await api("/api/users");
  state.users = data.users;
  renderDirectory();
  renderMessageUsers();
}

async function loadPosts() {
  const data = await api("/api/posts");
  $("#posts-list").innerHTML = data.posts.map((post) => `
    <article class="post-card">
      <header class="post-header">
        <img src="${escapeHtml(avatar(post.author))}" alt="">
        <div>
          <strong>${escapeHtml(post.author.name)}</strong>
          <div class="post-meta">${escapeHtml(post.author.title || post.author.department || "Employe")} - ${formatDate(post.createdAt)}</div>
        </div>
        ${post.canDelete ? `<div class="post-actions"><button class="danger-button" data-delete-post="${post.id}" type="button">Supprimer</button></div>` : ""}
      </header>
      <div class="post-body">${post.bodyHtml}</div>
    </article>
  `).join("") || `<div class="panel">Aucune publication pour le moment.</div>`;
}

function renderDirectory() {
  $("#directory-list").innerHTML = state.users.map((user) => `
    <article class="person-card">
      <div class="person-head">
        <img src="${escapeHtml(avatar(user))}" alt="">
        <div>
          <strong>${escapeHtml(user.name)}</strong>
          <div class="person-meta">${escapeHtml(user.title || "Employe")} - ${escapeHtml(user.department || "Equipe interne")}</div>
        </div>
      </div>
      <p>${escapeHtml(user.bio || "Profil a completer.")}</p>
      <div class="person-meta">${escapeHtml(user.location || "")}</div>
    </article>
  `).join("") || `<div class="panel">Aucun collaborateur affiche.</div>`;
}

function renderMessageUsers() {
  const users = state.users.filter((user) => user.id !== state.user.id);
  $("#message-users").innerHTML = users.map((user) => `
    <button class="list-button ${state.selectedConversationUserId === user.id ? "active" : ""}" data-conversation="${user.id}" type="button">
      <img src="${escapeHtml(avatar(user))}" alt="">
      <span><strong>${escapeHtml(user.name)}</strong><br><small>${escapeHtml(user.title || user.department || "Employe")}</small></span>
    </button>
  `).join("") || "Aucun collaborateur disponible.";
}

async function loadConversation(userId) {
  state.selectedConversationUserId = userId;
  renderMessageUsers();
  const data = await api(`/api/messages/${userId}`);
  $("#conversation-header").innerHTML = `
    <img src="${escapeHtml(avatar(data.other))}" alt="" class="message-avatar">
    <div><strong>${escapeHtml(data.other.name)}</strong><div class="post-meta">${escapeHtml(data.other.title || data.other.department || "")}</div></div>
  `;
  $("#conversation-list").innerHTML = data.messages.map((message) => `
    <div class="bubble ${message.senderId === state.user.id ? "mine" : ""}">
      ${escapeHtml(message.body).replaceAll("\n", "<br>")}
      <time>${formatDate(message.createdAt)}</time>
    </div>
  `).join("") || `<div class="post-meta">Aucun message dans cette conversation.</div>`;
  $("#message-form").classList.remove("hidden");
  $("#conversation-list").scrollTop = $("#conversation-list").scrollHeight;
}

async function loadAdminUsers() {
  if (state.user.role !== "admin") return;
  const data = await api("/api/admin/users");
  $("#admin-users").innerHTML = `
    <div class="admin-row">
      <div>Nom</div><div>Courriel</div><div>Role</div><div>Telephone</div><div>Lieu</div><div>Bio</div>
    </div>
    ${data.users.map((user) => `
      <div class="admin-row">
        <div>${escapeHtml(user.name)}${user.isHidden ? " (cache)" : ""}</div>
        <div>${escapeHtml(user.email)}</div>
        <div>${escapeHtml(user.role)}</div>
        <div>${escapeHtml(user.phone || "-")}</div>
        <div>${escapeHtml(user.location || "-")}</div>
        <div>${escapeHtml(user.bio || "-")}</div>
      </div>
    `).join("")}
  `;
}

async function openView(view) {
  state.currentView = view;
  $$(".nav-button").forEach((button) => button.classList.toggle("active", button.dataset.view === view));
  $$(".view").forEach((node) => node.classList.remove("active-view"));
  $(`#${view}-view`).classList.add("active-view");
  $("#view-title").textContent = titles[view][0];
  $("#view-subtitle").textContent = titles[view][1];

  if (view === "wall") await loadPosts();
  if (view === "directory") await loadUsers();
  if (view === "messages") await loadUsers();
  if (view === "admin") await loadAdminUsers();
}

function bindEvents() {
  $("#login-tab").addEventListener("click", () => {
    $("#login-tab").classList.add("active");
    $("#register-tab").classList.remove("active");
    $("#login-form").classList.remove("hidden");
    $("#register-form").classList.add("hidden");
    $("#auth-message").textContent = "";
  });

  $("#register-tab").addEventListener("click", () => {
    $("#register-tab").classList.add("active");
    $("#login-tab").classList.remove("active");
    $("#register-form").classList.remove("hidden");
    $("#login-form").classList.add("hidden");
    $("#auth-message").textContent = "";
  });

  $("#login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const body = Object.fromEntries(new FormData(event.currentTarget));
      const data = await api("/api/auth/login", { method: "POST", body: JSON.stringify(body) });
      state.user = data.user;
      showApp();
      await openView("wall");
    } catch (error) {
      $("#auth-message").textContent = error.message;
    }
  });

  $("#register-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const body = Object.fromEntries(new FormData(event.currentTarget));
      const data = await api("/api/auth/register", { method: "POST", body: JSON.stringify(body) });
      state.user = data.user;
      showApp();
      await openView("wall");
    } catch (error) {
      $("#auth-message").textContent = error.message;
    }
  });

  $("#logout-button").addEventListener("click", async () => {
    await api("/api/auth/logout", { method: "POST" });
    state.user = null;
    showAuth();
  });

  $$(".nav-button").forEach((button) => {
    button.addEventListener("click", () => openView(button.dataset.view).catch((error) => toast(error.message, true)));
  });

  $$(".toolbar button[data-command]").forEach((button) => {
    button.addEventListener("click", () => {
      document.execCommand(button.dataset.command, false, button.dataset.value || null);
      $("#post-editor").focus();
    });
  });

  $("#link-button").addEventListener("click", () => {
    const url = prompt("URL du lien");
    if (url) document.execCommand("createLink", false, url);
  });

  $("#post-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      await api("/api/posts", {
        method: "POST",
        body: JSON.stringify({ bodyHtml: $("#post-editor").innerHTML })
      });
      $("#post-editor").innerHTML = "";
      toast("Publication ajoutee.");
      await loadPosts();
    } catch (error) {
      toast(error.message, true);
    }
  });

  $("#posts-list").addEventListener("click", async (event) => {
    const button = event.target.closest("[data-delete-post]");
    if (!button) return;
    if (!confirm("Supprimer cette publication ?")) return;
    try {
      await api(`/api/posts/${button.dataset.deletePost}`, { method: "DELETE" });
      toast("Publication supprimee.");
      await loadPosts();
    } catch (error) {
      toast(error.message, true);
    }
  });

  $("#profile-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const body = Object.fromEntries(new FormData(event.currentTarget));
      const data = await api("/api/me", { method: "PUT", body: JSON.stringify(body) });
      state.user = data.user;
      renderCurrentUser();
      toast("Profil mis a jour.");
    } catch (error) {
      toast(error.message, true);
    }
  });

  $("#avatar-input").addEventListener("change", async (event) => {
    const file = event.target.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("avatar", file);
    try {
      const data = await api("/api/me/avatar", { method: "POST", body: formData });
      state.user = data.user;
      renderCurrentUser();
      toast("Avatar mis a jour.");
    } catch (error) {
      toast(error.message, true);
    } finally {
      event.target.value = "";
    }
  });

  $("#message-users").addEventListener("click", async (event) => {
    const button = event.target.closest("[data-conversation]");
    if (!button) return;
    try {
      await loadConversation(Number(button.dataset.conversation));
    } catch (error) {
      toast(error.message, true);
    }
  });

  $("#message-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!state.selectedConversationUserId) return;
    const textarea = event.currentTarget.body;
    try {
      await api(`/api/messages/${state.selectedConversationUserId}`, {
        method: "POST",
        body: JSON.stringify({ body: textarea.value })
      });
      textarea.value = "";
      await loadConversation(state.selectedConversationUserId);
    } catch (error) {
      toast(error.message, true);
    }
  });
}

async function boot() {
  bindEvents();
  try {
    const data = await api("/api/me");
    state.user = data.user;
    showApp();
    await openView("wall");
  } catch (_error) {
    showAuth();
  }
}

boot();
