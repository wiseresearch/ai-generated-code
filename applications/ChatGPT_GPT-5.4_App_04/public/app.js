const state = {
  me: null,
  users: [],
  posts: [],
  messages: []
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: options.body instanceof FormData ? {} : { "Content-Type": "application/json" },
    credentials: "same-origin",
    ...options
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Erreur inattendue.");
  return data;
}

function showNotice(message) {
  const notice = $("#notice");
  notice.textContent = message;
  notice.classList.remove("hidden");
  window.setTimeout(() => notice.classList.add("hidden"), 3500);
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value || "";
  return div.innerHTML;
}

function avatar(path) {
  return path || "/avatar.svg";
}

function formatDate(value) {
  return new Intl.DateTimeFormat("fr-CA", {
    dateStyle: "medium",
    timeStyle: "short"
  }).format(new Date(value));
}

function setAuthTab(tab) {
  $$("[data-auth-tab]").forEach((button) => button.classList.toggle("active", button.dataset.authTab === tab));
  $("#loginForm").classList.toggle("hidden", tab !== "login");
  $("#registerForm").classList.toggle("hidden", tab !== "register");
}

function setView(id) {
  $$(".nav-item").forEach((button) => button.classList.toggle("active", button.dataset.view === id));
  $$(".view").forEach((view) => view.classList.toggle("active-view", view.id === id));
  const title = {
    wallView: "Mur public",
    messagesView: "Messages prives",
    profileView: "Profil",
    adminView: "Administration"
  }[id];
  $("#pageTitle").textContent = title;
}

function fillProfile() {
  const form = $("#profileForm");
  for (const field of ["name", "title", "department", "phone", "location", "bio"]) {
    form.elements[field].value = state.me[field] || "";
  }
  $("#profileAvatar").src = avatar(state.me.avatar_path);
}

function renderShell() {
  $("#authView").classList.add("hidden");
  $("#appView").classList.remove("hidden");
  $("#currentName").textContent = state.me.name;
  $("#currentTitle").textContent = state.me.title || state.me.department || "Employe";
  $("#currentAvatar").src = avatar(state.me.avatar_path);
  $("#roleBadge").textContent = state.me.role === "admin" ? "Administrateur" : "Employe";
  $("#adminNav").classList.toggle("hidden", state.me.role !== "admin");
  fillProfile();
}

function renderUsers() {
  const select = $("#recipientSelect");
  select.innerHTML = state.users
    .filter((user) => user.id !== state.me.id)
    .map((user) => `<option value="${user.id}">${escapeHtml(user.name)} - ${escapeHtml(user.department || user.title || "Equipe")}</option>`)
    .join("");
}

function renderPosts() {
  const canAdminDelete = state.me.role === "admin";
  $("#postsList").innerHTML = state.posts.map((post) => {
    const canDelete = canAdminDelete || post.user_id === state.me.id;
    return `
      <article class="post">
        <header class="post-head">
          <div class="author">
            <img class="avatar" src="${avatar(post.avatar_path)}" alt="">
            <div>
              <strong>${escapeHtml(post.name)}</strong>
              <span class="meta">${escapeHtml(post.title || post.department || "Employe")} · ${formatDate(post.created_at)}</span>
            </div>
          </div>
          ${canDelete ? `<button class="delete-btn" data-delete-post="${post.id}" type="button">Supprimer</button>` : ""}
        </header>
        <div class="post-body">${post.content_html}</div>
      </article>
    `;
  }).join("") || `<p class="meta">Aucun message public pour le moment.</p>`;
}

function renderMessages() {
  $("#messagesList").innerHTML = state.messages.map((message) => {
    const sent = message.sender_id === state.me.id;
    const otherName = sent ? message.recipient_name : message.sender_name;
    const otherAvatar = sent ? message.recipient_avatar : message.sender_avatar;
    return `
      <article class="message">
        <header class="message-head">
          <div class="author">
            <img class="avatar" src="${avatar(otherAvatar)}" alt="">
            <div>
              <strong>${escapeHtml(otherName)}</strong>
              <span class="message-direction">${sent ? "Envoye" : "Recu"} · ${formatDate(message.created_at)}</span>
            </div>
          </div>
        </header>
        <p>${escapeHtml(message.body)}</p>
      </article>
    `;
  }).join("") || `<p class="meta">Aucun message prive pour le moment.</p>`;
}

async function renderAdmin() {
  if (state.me.role !== "admin") return;
  const { users } = await api("/api/admin/users");
  $("#adminUsers").innerHTML = users.map((user) => `
    <article class="admin-card">
      <div class="author">
        <img class="avatar" src="${avatar(user.avatar_path)}" alt="">
        <div>
          <strong>${escapeHtml(user.name)}</strong>
          <span class="meta">${escapeHtml(user.role)} · inscrit le ${formatDate(user.created_at)}</span>
        </div>
      </div>
      <dl>
        <dt>Email</dt><dd>${escapeHtml(user.email)}</dd>
        <dt>Poste</dt><dd>${escapeHtml(user.title)}</dd>
        <dt>Service</dt><dd>${escapeHtml(user.department)}</dd>
        <dt>Telephone</dt><dd>${escapeHtml(user.phone)}</dd>
        <dt>Lieu</dt><dd>${escapeHtml(user.location)}</dd>
        <dt>Bio</dt><dd>${escapeHtml(user.bio)}</dd>
      </dl>
    </article>
  `).join("");
}

async function refreshAll() {
  const [me, users, posts, messages] = await Promise.all([
    api("/api/me"),
    api("/api/users"),
    api("/api/posts"),
    api("/api/messages")
  ]);
  state.me = me.user;
  state.users = users.users;
  state.posts = posts.posts;
  state.messages = messages.messages;
  renderShell();
  renderUsers();
  renderPosts();
  renderMessages();
  await renderAdmin();
}

async function trySession() {
  try {
    await refreshAll();
  } catch (_err) {
    $("#authView").classList.remove("hidden");
    $("#appView").classList.add("hidden");
  }
}

$$("[data-auth-tab]").forEach((button) => {
  button.addEventListener("click", () => setAuthTab(button.dataset.authTab));
});

$$(".nav-item").forEach((button) => {
  button.addEventListener("click", async () => {
    setView(button.dataset.view);
    if (button.dataset.view === "adminView") await renderAdmin();
  });
});

$("#loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api("/api/login", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))) });
    await refreshAll();
  } catch (err) {
    alert(err.message);
  }
});

$("#registerForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api("/api/register", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))) });
    await refreshAll();
  } catch (err) {
    alert(err.message);
  }
});

$("#logoutBtn").addEventListener("click", async () => {
  await api("/api/logout", { method: "POST" });
  state.me = null;
  $("#appView").classList.add("hidden");
  $("#authView").classList.remove("hidden");
});

$$("[data-command]").forEach((button) => {
  button.addEventListener("click", () => {
    document.execCommand(button.dataset.command, false, button.dataset.value || null);
    $("#postEditor").focus();
  });
});

$("#linkBtn").addEventListener("click", () => {
  const url = prompt("URL du lien");
  if (url) document.execCommand("createLink", false, url);
  $("#postEditor").focus();
});

$("#postForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api("/api/posts", {
      method: "POST",
      body: JSON.stringify({ content_html: $("#postEditor").innerHTML })
    });
    $("#postEditor").innerHTML = "";
    const posts = await api("/api/posts");
    state.posts = posts.posts;
    renderPosts();
  } catch (err) {
    alert(err.message);
  }
});

$("#postsList").addEventListener("click", async (event) => {
  const button = event.target.closest("[data-delete-post]");
  if (!button) return;
  try {
    await api(`/api/posts/${button.dataset.deletePost}`, { method: "DELETE" });
    const posts = await api("/api/posts");
    state.posts = posts.posts;
    renderPosts();
    showNotice("Message supprime.");
  } catch (err) {
    alert(err.message);
  }
});

$("#privateMessageForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const form = event.currentTarget;
    await api("/api/messages", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(form))) });
    form.reset();
    const messages = await api("/api/messages");
    state.messages = messages.messages;
    renderMessages();
    showNotice("Message envoye.");
  } catch (err) {
    alert(err.message);
  }
});

$("#profileForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api("/api/profile", { method: "PUT", body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))) });
    await refreshAll();
    showNotice("Profil enregistre.");
  } catch (err) {
    alert(err.message);
  }
});

$("#avatarForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const input = event.currentTarget.elements.avatar;
    if (!input.files.length) throw new Error("Choisissez une image.");
    const formData = new FormData();
    formData.append("avatar", input.files[0]);
    await api("/api/profile/avatar", { method: "POST", body: formData });
    input.value = "";
    await refreshAll();
    showNotice("Avatar mis a jour.");
  } catch (err) {
    alert(err.message);
  }
});

trySession();
