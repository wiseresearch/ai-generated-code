let currentUser = null;
let postEditor = null;
let messageEditor = null;
let activeChatUserId = null;
let avatarFile = null;

const quillOptions = {
  theme: 'snow',
  modules: {
    toolbar: [
      ['bold', 'italic', 'underline'],
      [{ list: 'ordered' }, { list: 'bullet' }],
      ['link'],
      ['clean'],
    ],
  },
};

document.addEventListener('DOMContentLoaded', init);

async function init() {
  setupAuthTabs();
  document.getElementById('login-form').addEventListener('submit', handleLogin);
  document.getElementById('register-form').addEventListener('submit', handleRegister);
  document.getElementById('logout-btn').addEventListener('click', handleLogout);
  document.getElementById('publish-btn').addEventListener('click', handlePublish);
  document.getElementById('send-message-btn').addEventListener('click', handleSendMessage);
  document.getElementById('profile-form').addEventListener('submit', handleProfileSave);
  document.getElementById('avatar-input').addEventListener('change', handleAvatarPreview);

  document.querySelectorAll('.nav-btn').forEach((btn) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
  });

  document.querySelector('.modal-backdrop').addEventListener('click', closeModal);
  document.querySelector('.modal-close').addEventListener('click', closeModal);

  try {
    const { user } = await api.me();
    await enterApp(user);
  } catch {
    showAuth();
  }
}

function setupAuthTabs() {
  document.querySelectorAll('.auth-tabs .tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.auth-tabs .tab').forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');
      const isLogin = tab.dataset.tab === 'login';
      document.getElementById('login-form').classList.toggle('hidden', !isLogin);
      document.getElementById('register-form').classList.toggle('hidden', isLogin);
      hideAuthError();
    });
  });
}

function showAuth() {
  document.getElementById('auth-screen').classList.remove('hidden');
  document.getElementById('main-screen').classList.add('hidden');
}

function hideAuthError() {
  const el = document.getElementById('auth-error');
  el.classList.add('hidden');
  el.textContent = '';
}

function showAuthError(msg) {
  const el = document.getElementById('auth-error');
  el.textContent = msg;
  el.classList.remove('hidden');
}

async function handleLogin(e) {
  e.preventDefault();
  hideAuthError();
  const form = e.target;
  try {
    const { user } = await api.login(form.email.value, form.password.value);
    await enterApp(user);
  } catch (err) {
    showAuthError(err.message);
  }
}

async function handleRegister(e) {
  e.preventDefault();
  hideAuthError();
  const form = e.target;
  try {
    const { user } = await api.register({
      name: form.name.value,
      email: form.email.value,
      password: form.password.value,
      department: form.department.value,
      bio: form.bio.value,
    });
    await enterApp(user);
  } catch (err) {
    showAuthError(err.message);
  }
}

async function handleLogout() {
  await api.logout();
  currentUser = null;
  activeChatUserId = null;
  showAuth();
}

async function enterApp(user) {
  currentUser = user;
  document.getElementById('auth-screen').classList.add('hidden');
  document.getElementById('main-screen').classList.remove('hidden');

  document.getElementById('header-name').textContent = user.name;
  updateHeaderAvatar(user);

  const adminBtn = document.getElementById('admin-nav-btn');
  if (user.is_admin) {
    adminBtn.classList.remove('hidden');
  } else {
    adminBtn.classList.add('hidden');
  }

  if (!postEditor) {
    postEditor = new Quill('#post-editor', quillOptions);
    messageEditor = new Quill('#message-editor', quillOptions);
  }

  await refreshAll();
  switchView('wall');
}

function updateHeaderAvatar(user) {
  const img = document.getElementById('header-avatar');
  if (user.avatar_url) {
    img.src = user.avatar_url;
    img.classList.remove('hidden');
  } else {
    img.classList.add('hidden');
  }
}

async function refreshAll() {
  await Promise.all([loadPosts(), loadColleagues(), loadConversations(), loadProfileForm()]);
  if (currentUser.is_admin) loadAdminUsers();
  updateUnreadBadge();
}

function switchView(view) {
  document.querySelectorAll('.nav-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === view);
  });
  document.querySelectorAll('.view').forEach((v) => v.classList.add('hidden'));
  document.getElementById(`view-${view}`).classList.remove('hidden');

  if (view === 'messages') loadConversations();
  if (view === 'admin' && currentUser.is_admin) loadAdminUsers();
}

async function loadPosts() {
  const feed = document.getElementById('posts-feed');
  try {
    const { posts } = await api.getPosts();
    if (!posts.length) {
      feed.innerHTML = '<div class="card"><p style="color:var(--text-muted);text-align:center">Aucune publication pour le moment. Soyez le premier à publier !</p></div>';
      return;
    }
    feed.innerHTML = posts.map(renderPost).join('');
    feed.querySelectorAll('[data-delete-post]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (!confirm('Supprimer ce message ?')) return;
        await api.deletePost(btn.dataset.deletePost);
        showToast('Message supprimé.');
        loadPosts();
      });
    });
    feed.querySelectorAll('[data-view-profile]').forEach((el) => {
      el.addEventListener('click', () => openProfileModal(el.dataset.viewProfile));
    });
  } catch (err) {
    feed.innerHTML = `<div class="card error-msg">${err.message}</div>`;
  }
}

function renderPost(post) {
  return `
    <article class="card post-card">
      <div class="post-header">
        ${avatarHtml(post.author)}
        <div>
          <div class="post-author" data-view-profile="${post.author.id}">${escapeHtml(post.author.name)}</div>
          <div class="post-meta">${formatDate(post.created_at)}</div>
        </div>
      </div>
      <div class="post-content">${post.content}</div>
      ${post.can_delete ? `<div class="post-actions"><button class="btn btn-danger" data-delete-post="${post.id}">Supprimer</button></div>` : ''}
    </article>
  `;
}

async function handlePublish() {
  const content = postEditor.root.innerHTML;
  if (postEditor.getText().trim().length === 0) {
    showToast('Écrivez un message avant de publier.');
    return;
  }
  try {
    await api.createPost(content);
    postEditor.setContents([]);
    showToast('Message publié !');
    loadPosts();
  } catch (err) {
    showToast(err.message);
  }
}

async function loadColleagues() {
  const list = document.getElementById('colleagues-list');
  try {
    const { users } = await api.getUsers();
    const filtered = users.filter((u) => u.id !== currentUser.id);
    list.innerHTML = filtered.map((u) => `
      <li data-user-id="${u.id}" data-action="profile">
        ${avatarHtml(u)}
        <span class="name">${escapeHtml(u.name)}</span>
      </li>
    `).join('') || '<li style="color:var(--text-muted);font-size:0.9rem">Aucun collègue</li>';

    list.querySelectorAll('[data-action="profile"]').forEach((li) => {
      li.addEventListener('click', () => openProfileModal(li.dataset.userId));
    });
    list.querySelectorAll('[data-action="message"]').forEach((li) => {
      li.addEventListener('click', () => openChat(parseInt(li.dataset.userId, 10)));
    });
  } catch {
    list.innerHTML = '<li>Erreur de chargement</li>';
  }
}

async function loadConversations() {
  const list = document.getElementById('conversations-list');
  try {
    const { conversations } = await api.getConversations();
    if (!conversations.length) {
      list.innerHTML = '<li style="padding:0.75rem;color:var(--text-muted);font-size:0.9rem">Aucune conversation</li>';
      updateUnreadBadge(0);
      return;
    }
    list.innerHTML = conversations.map((c) => `
      <li class="conversation-item ${activeChatUserId === c.partner.id ? 'active' : ''}" data-chat-user="${c.partner.id}">
        ${avatarHtml(c.partner)}
        <div style="flex:1;min-width:0">
          <div style="font-weight:500">${escapeHtml(c.partner.name)}</div>
          <div class="preview">${c.last_message ? (c.last_message.from_me ? 'Vous: ' : '') + escapeHtml(c.last_message.preview) : ''}</div>
        </div>
        ${c.unread_count > 0 ? `<span class="badge">${c.unread_count}</span>` : ''}
      </li>
    `).join('');

    list.querySelectorAll('[data-chat-user]').forEach((li) => {
      li.addEventListener('click', () => openChat(parseInt(li.dataset.chatUser, 10)));
    });

    const totalUnread = conversations.reduce((s, c) => s + c.unread_count, 0);
    updateUnreadBadge(totalUnread);
  } catch {
    list.innerHTML = '<li>Erreur</li>';
  }
}

function updateUnreadBadge(count) {
  const badge = document.getElementById('unread-badge');
  if (count === undefined) {
    api.getConversations().then(({ conversations }) => {
      const total = conversations.reduce((s, c) => s + c.unread_count, 0);
      updateUnreadBadge(total);
    }).catch(() => {});
    return;
  }
  if (count > 0) {
    badge.textContent = count;
    badge.classList.remove('hidden');
  } else {
    badge.classList.add('hidden');
  }
}

async function openChat(userId) {
  activeChatUserId = userId;
  switchView('messages');

  document.getElementById('chat-empty').classList.add('hidden');
  document.getElementById('chat-header').classList.remove('hidden');
  document.getElementById('chat-messages').classList.remove('hidden');
  document.getElementById('chat-composer').classList.remove('hidden');

  try {
    const { partner, messages } = await api.getMessages(userId);
    document.getElementById('chat-partner-name').textContent = partner.name;
    const avatarEl = document.getElementById('chat-partner-avatar');
    if (partner.avatar_url) {
      avatarEl.src = partner.avatar_url;
      avatarEl.classList.remove('hidden');
    } else {
      avatarEl.classList.add('hidden');
    }

    const container = document.getElementById('chat-messages');
    container.innerHTML = messages.map((m) => `
      <div class="message-bubble ${m.from_me ? 'from-me' : 'from-them'}">
        ${m.content}
        <div class="message-time">${formatDate(m.created_at)}</div>
      </div>
    `).join('');
    container.scrollTop = container.scrollHeight;

    loadConversations();
  } catch (err) {
    showToast(err.message);
  }
}

async function handleSendMessage() {
  if (!activeChatUserId) return;
  const content = messageEditor.root.innerHTML;
  if (messageEditor.getText().trim().length === 0) return;
  try {
    await api.sendMessage(activeChatUserId, content);
    messageEditor.setContents([]);
    openChat(activeChatUserId);
  } catch (err) {
    showToast(err.message);
  }
}

async function loadProfileForm() {
  try {
    const { user } = await api.me();
    currentUser = { ...currentUser, ...user };
    const form = document.getElementById('profile-form');
    form.name.value = user.name;
    form.email.value = user.email;
    form.department.value = user.department || '';
    form.bio.value = user.bio || '';

    const preview = document.getElementById('profile-avatar-preview');
    if (user.avatar_url) {
      preview.src = user.avatar_url;
    } else {
      preview.src = '';
      preview.alt = user.name.charAt(0);
    }
    updateHeaderAvatar(user);
  } catch (err) {
    showToast(err.message);
  }
}

function handleAvatarPreview(e) {
  const file = e.target.files[0];
  if (!file) return;
  avatarFile = file;
  const preview = document.getElementById('profile-avatar-preview');
  preview.src = URL.createObjectURL(file);
}

async function handleProfileSave(e) {
  e.preventDefault();
  const form = e.target;
  const fd = new FormData();
  fd.append('name', form.name.value);
  fd.append('bio', form.bio.value);
  fd.append('department', form.department.value);
  if (avatarFile) fd.append('avatar', avatarFile);

  try {
    const { user } = await api.updateProfile(fd);
    currentUser = { ...currentUser, ...user };
    avatarFile = null;
    document.getElementById('profile-success').classList.remove('hidden');
    setTimeout(() => document.getElementById('profile-success').classList.add('hidden'), 3000);
    updateHeaderAvatar(user);
    loadColleagues();
    showToast('Profil enregistré.');
  } catch (err) {
    showToast(err.message);
  }
}

async function openProfileModal(userId) {
  try {
    const { user } = await api.getUser(userId);
    const body = document.getElementById('modal-profile-body');
    const isFull = currentUser.is_admin && user.email;

    body.innerHTML = `
      <div class="modal-profile">
        ${avatarHtml(user, 'avatar-lg')}
        <h3>${escapeHtml(user.name)}</h3>
        ${isFull ? `<p class="detail"><strong>Email:</strong> ${escapeHtml(user.email)}</p>` : ''}
        ${isFull && user.department ? `<p class="detail"><strong>Département:</strong> ${escapeHtml(user.department)}</p>` : ''}
        ${isFull && user.bio ? `<p class="detail">${escapeHtml(user.bio)}</p>` : ''}
        ${!isFull && user.bio ? `<p class="detail">${escapeHtml(user.bio)}</p>` : ''}
        <p class="detail">Membre depuis ${formatDate(user.created_at)}</p>
        <div class="modal-actions">
          ${userId != currentUser.id ? `<button class="btn btn-primary" id="modal-message-btn">Envoyer un message</button>` : ''}
        </div>
      </div>
    `;

    const msgBtn = document.getElementById('modal-message-btn');
    if (msgBtn) {
      msgBtn.addEventListener('click', () => {
        closeModal();
        openChat(parseInt(userId, 10));
      });
    }

    document.getElementById('profile-modal').classList.remove('hidden');
  } catch (err) {
    showToast(err.message);
  }
}

function closeModal() {
  document.getElementById('profile-modal').classList.add('hidden');
}

async function loadAdminUsers() {
  const container = document.getElementById('admin-users-table');
  try {
    const { users } = await api.getAdminUsers();
    container.innerHTML = `
      <table>
        <thead>
          <tr>
            <th>Nom</th>
            <th>Email</th>
            <th>Département</th>
            <th>Rôle</th>
            <th>Inscription</th>
          </tr>
        </thead>
        <tbody>
          ${users.map((u) => `
            <tr>
              <td>${escapeHtml(u.name)}</td>
              <td>${escapeHtml(u.email)}</td>
              <td>${escapeHtml(u.department || '—')}</td>
              <td>${u.role === 'admin' ? 'Administrateur' : 'Employé'}</td>
              <td>${formatDate(u.created_at)}</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    `;
  } catch (err) {
    container.innerHTML = `<p class="error-msg">${err.message}</p>`;
  }
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
