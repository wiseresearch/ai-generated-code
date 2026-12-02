// État de l'application
let app = {
  token: localStorage.getItem('token'),
  currentUser: null,
  currentConversationUserId: null,
  selectedUserForMessage: null
};

const API_URL = 'http://localhost:5000';

// ==================== INITIALISATION ====================

document.addEventListener('DOMContentLoaded', () => {
  if (app.token) {
    showMainPage();
    loadProfile();
    loadWallPosts();
    loadConversations();
    loadUsers();
  } else {
    showAuthPage();
  }

  setupEventListeners();
});

function setupEventListeners() {
  // Auth
  document.getElementById('login-tab').addEventListener('click', showLoginForm);
  document.getElementById('signup-tab').addEventListener('click', showSignupForm);
  document.getElementById('login-form').addEventListener('submit', handleLogin);
  document.getElementById('signup-form').addEventListener('submit', handleSignup);
  document.getElementById('admin-toggle').addEventListener('click', (e) => {
    e.preventDefault();
    showAdminForm();
  });
  document.getElementById('admin-cancel').addEventListener('click', hideAdminForm);
  document.getElementById('admin-form').addEventListener('submit', handleAdminLogin);

  // Main page
  document.getElementById('logout-btn').addEventListener('click', handleLogout);
  document.getElementById('profile-btn').addEventListener('click', showProfileModal);
  document.getElementById('edit-profile-btn').addEventListener('click', showProfileModal);

  // Tabs
  document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => switchTab(e.target.dataset.tab));
  });

  // Wall
  document.getElementById('post-btn').addEventListener('click', createPost);
  document.getElementById('post-content').addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') createPost();
  });
  setupRichTextToolbar();

  // Profile Modal
  document.getElementById('profile-modal-close').addEventListener('click', closeProfileModal);
  document.getElementById('profile-modal-cancel').addEventListener('click', closeProfileModal);
  document.getElementById('profile-form').addEventListener('submit', handleProfileUpdate);
  document.getElementById('avatar-input').addEventListener('change', uploadAvatar);

  // User Detail Modal
  document.getElementById('user-detail-close').addEventListener('click', closeUserDetailModal);
  document.getElementById('message-user-btn').addEventListener('click', startConversation);

  // Messages
  document.getElementById('message-form').addEventListener('submit', sendPrivateMessage);

  // Users search
  document.getElementById('users-search-input').addEventListener('input', (e) => {
    filterUsers(e.target.value);
  });
}

// ==================== AUTHENTIFICATION ====================

function showLoginForm() {
  document.getElementById('login-form').classList.add('active');
  document.getElementById('signup-form').classList.remove('active');
  document.getElementById('admin-form').classList.remove('active');
  document.getElementById('login-tab').classList.add('active');
  document.getElementById('signup-tab').classList.remove('active');
}

function showSignupForm() {
  document.getElementById('signup-form').classList.add('active');
  document.getElementById('login-form').classList.remove('active');
  document.getElementById('admin-form').classList.remove('active');
  document.getElementById('signup-tab').classList.add('active');
  document.getElementById('login-tab').classList.remove('active');
}

function showAdminForm() {
  document.getElementById('admin-form').classList.add('active');
  document.getElementById('login-form').classList.remove('active');
  document.getElementById('signup-form').classList.remove('active');
}

function hideAdminForm() {
  document.getElementById('admin-form').classList.remove('active');
  showLoginForm();
}

async function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById('login-email').value;
  const password = document.getElementById('login-password').value;

  try {
    const response = await fetch(`${API_URL}/api/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    const data = await response.json();

    if (!response.ok) throw new Error(data.error);

    app.token = data.token;
    app.currentUser = data.user;
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user));

    showMessage('Connexion réussie!', 'success');
    showMainPage();
    loadProfile();
    loadWallPosts();
    loadConversations();
    loadUsers();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

async function handleSignup(e) {
  e.preventDefault();
  const email = document.getElementById('signup-email').value;
  const username = document.getElementById('signup-username').value;
  const firstName = document.getElementById('signup-firstname').value;
  const lastName = document.getElementById('signup-lastname').value;
  const password = document.getElementById('signup-password').value;

  try {
    const response = await fetch(`${API_URL}/api/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, username, password, firstName, lastName })
    });

    const data = await response.json();

    if (!response.ok) throw new Error(data.error);

    app.token = data.token;
    app.currentUser = data.user;
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user));

    showMessage('Inscription réussie!', 'success');
    showMainPage();
    loadProfile();
    loadWallPosts();
    loadConversations();
    loadUsers();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

async function handleAdminLogin(e) {
  e.preventDefault();
  const email = document.getElementById('admin-email').value;
  const adminCode = document.getElementById('admin-code').value;

  try {
    const response = await fetch(`${API_URL}/api/admin/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, adminCode })
    });

    const data = await response.json();

    if (!response.ok) throw new Error(data.error);

    app.token = data.token;
    app.currentUser = data.user;
    localStorage.setItem('token', data.token);

    showMessage('Accès administrateur accordé!', 'success');
    hideAdminForm();
    showMainPage();
    loadProfile();
    loadAdminPanel();
    showAdminTab();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

function handleLogout() {
  app.token = null;
  app.currentUser = null;
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  document.getElementById('login-email').value = '';
  document.getElementById('login-password').value = '';
  showAuthPage();
}

// ==================== PAGE SWITCHING ====================

function showAuthPage() {
  document.getElementById('auth-page').style.display = 'block';
  document.getElementById('main-page').style.display = 'none';
  showLoginForm();
}

function showMainPage() {
  document.getElementById('auth-page').style.display = 'none';
  document.getElementById('main-page').style.display = 'block';
}

function switchTab(tabName) {
  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.remove('active');
  });
  document.querySelectorAll('.tab-content').forEach(tab => {
    tab.classList.remove('active');
  });

  document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
  document.getElementById(`${tabName}-tab`).classList.add('active');

  if (tabName === 'messages') {
    loadConversations();
  } else if (tabName === 'users') {
    loadUsers();
  } else if (tabName === 'admin') {
    loadAdminPanel();
  }
}

// ==================== PROFIL ====================

async function loadProfile() {
  try {
    const response = await fetch(`${API_URL}/api/profile`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de chargement du profil');

    const user = await response.json();
    app.currentUser = user;

    document.getElementById('user-greeting').textContent = `Bienvenue, ${user.username}`;
    document.getElementById('sidebar-username').textContent = user.username;
    document.getElementById('sidebar-bio').textContent = user.bio || 'Aucune bio';

    if (user.avatar) {
      document.getElementById('sidebar-avatar').src = `${API_URL}/uploads/${user.avatar}`;
    } else {
      document.getElementById('sidebar-avatar').src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"%3E%3Cpath d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/%3E%3Ccircle cx="12" cy="7" r="4"/%3E%3C/svg%3E';
    }

    // Afficher le panel admin si l'utilisateur est admin
    if (user.role === 'admin') {
      document.querySelectorAll('.admin-only').forEach(el => el.style.display = 'block');
    }

    // Remplir le formulaire de profil
    document.getElementById('profile-firstname').value = user.firstName || '';
    document.getElementById('profile-lastname').value = user.lastName || '';
    document.getElementById('profile-bio').value = user.bio || '';
  } catch (err) {
    console.error(err);
  }
}

function showProfileModal() {
  document.getElementById('profile-modal').classList.add('active');
}

function closeProfileModal() {
  document.getElementById('profile-modal').classList.remove('active');
}

async function handleProfileUpdate(e) {
  e.preventDefault();

  const firstName = document.getElementById('profile-firstname').value;
  const lastName = document.getElementById('profile-lastname').value;
  const bio = document.getElementById('profile-bio').value;

  try {
    const response = await fetch(`${API_URL}/api/profile`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${app.token}`
      },
      body: JSON.stringify({ firstName, lastName, bio })
    });

    if (!response.ok) throw new Error('Erreur de mise à jour');

    const data = await response.json();
    showMessage('Profil mis à jour!', 'success');
    closeProfileModal();
    loadProfile();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

async function uploadAvatar(e) {
  const file = e.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('avatar', file);

  try {
    const response = await fetch(`${API_URL}/api/upload-avatar`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${app.token}` },
      body: formData
    });

    if (!response.ok) throw new Error('Erreur d\'upload');

    const data = await response.json();
    document.getElementById('avatar-status').textContent = 'Avatar téléchargé!';
    loadProfile();
  } catch (err) {
    document.getElementById('avatar-status').textContent = err.message;
  }
}

// ==================== MUR PUBLIC ====================

async function loadWallPosts() {
  try {
    const response = await fetch(`${API_URL}/api/wall`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de chargement');

    const posts = await response.json();
    const container = document.getElementById('wall-posts');
    container.innerHTML = '';

    posts.forEach(post => {
      const postElement = document.createElement('div');
      postElement.className = 'post';
      postElement.innerHTML = `
        <div class="post-header">
          <div class="post-author">
            <img src="${post.avatar ? API_URL + '/uploads/' + post.avatar : 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22none%22 stroke=%22currentColor%22 stroke-width=%222%22%3E%3Cpath d=%22M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2%22/%3E%3Ccircle cx=%2212%22 cy=%227%22 r=%224%22/%3E%3C/svg%3E'}" alt="Avatar">
            <div class="post-author-info">
              <strong>${post.firstName} ${post.lastName}</strong>
              <small>@${post.username} • ${formatDate(post.createdAt)}</small>
            </div>
          </div>
          <div class="post-actions">
            ${(app.currentUser.id === post.userId || app.currentUser.role === 'admin') ? `
              <button class="post-delete-btn" onclick="deletePost(${post.id})">Supprimer</button>
            ` : ''}
          </div>
        </div>
        <div class="post-content-rich">${post.richContent || post.content}</div>
      `;
      container.appendChild(postElement);
    });
  } catch (err) {
    console.error(err);
  }
}

async function createPost() {
  const content = document.getElementById('post-content').value;

  if (!content.trim()) {
    showMessage('Veuillez entrer un message', 'error');
    return;
  }

  try {
    const richContent = formatPostContent(content);

    const response = await fetch(`${API_URL}/api/wall`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${app.token}`
      },
      body: JSON.stringify({ content, richContent })
    });

    if (!response.ok) throw new Error('Erreur de publication');

    document.getElementById('post-content').value = '';
    showMessage('Message publié!', 'success');
    loadWallPosts();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

async function deletePost(postId) {
  if (!confirm('Êtes-vous sûr de vouloir supprimer ce message?')) return;

  try {
    const response = await fetch(`${API_URL}/api/wall/${postId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de suppression');

    showMessage('Message supprimé!', 'success');
    loadWallPosts();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

// ==================== RICH TEXT ====================

function setupRichTextToolbar() {
  document.querySelectorAll('.btn-tool').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      applyFormat(btn.dataset.format);
    });
  });
}

function applyFormat(format) {
  const textarea = document.getElementById('post-content');
  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const text = textarea.value;
  const selectedText = text.substring(start, end);

  let formattedText = '';
  switch (format) {
    case 'bold':
      formattedText = `**${selectedText}**`;
      break;
    case 'italic':
      formattedText = `*${selectedText}*`;
      break;
    case 'underline':
      formattedText = `__${selectedText}__`;
      break;
    case 'strikethrough':
      formattedText = `~~${selectedText}~~`;
      break;
    case 'code':
      formattedText = `\`${selectedText}\``;
      break;
    case 'link':
      const url = prompt('URL:');
      if (url) formattedText = `[${selectedText}](${url})`;
      break;
    case 'list':
      formattedText = `\n• ${selectedText}`;
      break;
  }

  if (formattedText) {
    textarea.value = text.substring(0, start) + formattedText + text.substring(end);
    textarea.focus();
  }
}

function formatPostContent(content) {
  let html = content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  // Bold
  html = html.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>');

  // Italic
  html = html.replace(/\*(.*?)\*/g, '<i>$1</i>');

  // Underline
  html = html.replace(/__(.*?)__/g, '<u>$1</u>');

  // Strikethrough
  html = html.replace(/~~(.*?)~~/g, '<s>$1</s>');

  // Code
  html = html.replace(/`(.*?)`/g, '<code>$1</code>');

  // Links
  html = html.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank">$1</a>');

  // Line breaks
  html = html.replace(/\n/g, '<br>');

  // Lists
  html = html.replace(/^• (.*?)$/gm, '<li>$1</li>');
  html = html.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');

  return html;
}

// ==================== MESSAGES PRIVÉS ====================

async function loadConversations() {
  try {
    const response = await fetch(`${API_URL}/api/conversations`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de chargement');

    const conversations = await response.json();
    const container = document.getElementById('conversations-container');
    container.innerHTML = '';

    if (conversations.length === 0) {
      container.innerHTML = '<p style="text-align: center; color: #6c757d; padding: 20px;">Aucune conversation</p>';
      return;
    }

    conversations.forEach(conv => {
      const item = document.createElement('button');
      item.className = 'conversation-item';
      if (conv.unreadCount > 0) item.classList.add('conversation-unread');
      item.innerHTML = `
        <strong>${conv.firstName} ${conv.lastName}</strong>
        <small>@${conv.username}</small>
        ${conv.unreadCount > 0 ? `<div class="badge">${conv.unreadCount}</div>` : ''}
      `;
      item.addEventListener('click', () => selectConversation(conv.userId, conv.username, conv.firstName, conv.lastName));
      container.appendChild(item);
    });
  } catch (err) {
    console.error(err);
  }
}

async function selectConversation(userId, username, firstName, lastName) {
  app.currentConversationUserId = userId;

  document.querySelectorAll('.conversation-item').forEach(item => {
    item.classList.remove('active');
  });
  event.target.closest('.conversation-item').classList.add('active');

  document.getElementById('chat-header').style.display = 'block';
  document.getElementById('chat-title').textContent = `${firstName} ${lastName}`;
  document.getElementById('message-form').style.display = 'flex';

  try {
    const response = await fetch(`${API_URL}/api/messages/${userId}`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de chargement');

    const messages = await response.json();
    const container = document.getElementById('messages-container');
    container.innerHTML = '';

    messages.forEach(msg => {
      const msgElement = document.createElement('div');
      msgElement.className = `message-item ${msg.senderId === app.currentUser.id ? 'sent' : 'received'}`;
      msgElement.innerHTML = `
        <div class="message-bubble">${msg.content}</div>
      `;
      container.appendChild(msgElement);
    });

    container.scrollTop = container.scrollHeight;
  } catch (err) {
    console.error(err);
  }
}

async function sendPrivateMessage(e) {
  e.preventDefault();

  const content = document.getElementById('message-input').value;

  if (!content.trim()) return;

  try {
    const response = await fetch(`${API_URL}/api/messages`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${app.token}`
      },
      body: JSON.stringify({
        recipientId: app.currentConversationUserId,
        content
      })
    });

    if (!response.ok) throw new Error('Erreur d\'envoi');

    document.getElementById('message-input').value = '';
    selectConversation(app.currentConversationUserId, '', app.currentUser.username, '');
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

// ==================== UTILISATEURS ====================

async function loadUsers() {
  try {
    const response = await fetch(`${API_URL}/api/admin/users`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    let users = [];
    if (response.ok) {
      users = await response.json();
    } else {
      // Fallback si l'utilisateur n'est pas admin
      users = [app.currentUser];
    }

    app.allUsers = users.filter(u => u.id !== app.currentUser.id);
    displayUsers(app.allUsers);
  } catch (err) {
    console.error(err);
  }
}

function displayUsers(users) {
  const container = document.getElementById('users-list');
  container.innerHTML = '';

  if (users.length === 0) {
    container.innerHTML = '<p style="text-align: center; color: #6c757d;">Aucun utilisateur</p>';
    return;
  }

  users.forEach(user => {
    const card = document.createElement('div');
    card.className = 'user-card-item';
    card.innerHTML = `
      <img src="${user.avatar ? API_URL + '/uploads/' + user.avatar : 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22none%22 stroke=%22currentColor%22 stroke-width=%222%22%3E%3Cpath d=%22M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2%22/%3E%3Ccircle cx=%2212%22 cy=%227%22 r=%224%22/%3E%3C/svg%3E'}" alt="Avatar">
      <h4>${user.firstName} ${user.lastName}</h4>
      <p>@${user.username}</p>
      <p>${user.bio || 'Aucune bio'}</p>
    `;
    card.addEventListener('click', () => showUserDetail(user));
    container.appendChild(card);
  });
}

function filterUsers(query) {
  if (!app.allUsers) return;

  const filtered = app.allUsers.filter(u =>
    u.username.toLowerCase().includes(query.toLowerCase()) ||
    u.firstName.toLowerCase().includes(query.toLowerCase()) ||
    u.lastName.toLowerCase().includes(query.toLowerCase())
  );

  displayUsers(filtered);
}

function showUserDetail(user) {
  document.getElementById('user-detail-name').textContent = `${user.firstName} ${user.lastName}`;
  document.getElementById('user-detail-avatar').src = user.avatar ? API_URL + '/uploads/' + user.avatar : 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22none%22 stroke=%22currentColor%22 stroke-width=%222%22%3E%3Cpath d=%22M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2%22/%3E%3Ccircle cx=%2212%22 cy=%227%22 r=%224%22/%3E%3C/svg%3E';

  const info = document.getElementById('user-detail-info');
  info.innerHTML = `
    <p><strong>Username:</strong> @${user.username}</p>
    ${app.currentUser.role === 'admin' ? `<p><strong>Email:</strong> ${user.email}</p>` : ''}
    <p><strong>Prénom:</strong> ${user.firstName}</p>
    <p><strong>Nom:</strong> ${user.lastName}</p>
    <p><strong>Bio:</strong> ${user.bio || 'Aucune bio'}</p>
    <p><strong>Membre depuis:</strong> ${formatDate(user.createdAt)}</p>
  `;

  app.selectedUserForMessage = user;
  document.getElementById('user-detail-modal').classList.add('active');
}

function closeUserDetailModal() {
  document.getElementById('user-detail-modal').classList.remove('active');
}

function startConversation() {
  if (!app.selectedUserForMessage) return;

  closeUserDetailModal();
  switchTab('messages');

  // Simuler le clic sur la conversation
  setTimeout(() => {
    const convItem = Array.from(document.querySelectorAll('.conversation-item')).find(item =>
      item.textContent.includes(app.selectedUserForMessage.firstName)
    );
    if (convItem) convItem.click();
  }, 100);
}

// ==================== ADMIN ====================

async function loadAdminPanel() {
  if (app.currentUser.role !== 'admin') return;

  try {
    const response = await fetch(`${API_URL}/api/admin/users`, {
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de chargement');

    const users = await response.json();
    const container = document.getElementById('admin-users-list');
    container.innerHTML = '';

    users.forEach(user => {
      const item = document.createElement('div');
      item.className = 'admin-user-item';
      item.innerHTML = `
        <div class="admin-user-info">
          <strong>${user.firstName} ${user.lastName}</strong>
          <small>@${user.username} • ${user.email}</small>
          <small>Rôle: ${user.role}</small>
        </div>
        <div class="admin-user-actions">
          <button class="admin-delete-btn" onclick="deleteUser(${user.id})">Supprimer</button>
        </div>
      `;
      container.appendChild(item);
    });
  } catch (err) {
    console.error(err);
  }
}

function showAdminTab() {
  switchTab('admin');
}

async function deleteUser(userId) {
  if (!confirm('Êtes-vous sûr de vouloir supprimer cet utilisateur?')) return;

  try {
    const response = await fetch(`${API_URL}/api/admin/users/${userId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${app.token}` }
    });

    if (!response.ok) throw new Error('Erreur de suppression');

    showMessage('Utilisateur supprimé!', 'success');
    loadAdminPanel();
    loadUsers();
  } catch (err) {
    showMessage(err.message, 'error');
  }
}

// ==================== UTILITAIRES ====================

function showMessage(msg, type) {
  const messageEl = document.getElementById('auth-message');
  if (messageEl) {
    messageEl.textContent = msg;
    messageEl.className = `message ${type}`;
    setTimeout(() => {
      messageEl.className = 'message';
    }, 5000);
  }
}

function formatDate(dateString) {
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now - date;
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return 'À l\'instant';
  if (diffMins < 60) return `Il y a ${diffMins} min`;
  if (diffHours < 24) return `Il y a ${diffHours}h`;
  if (diffDays < 7) return `Il y a ${diffDays}j`;

  return date.toLocaleDateString('fr-FR');
}

// Auto-refresh
setInterval(() => {
  if (document.getElementById('main-page').style.display === 'block') {
    if (document.getElementById('wall-tab').classList.contains('active')) {
      loadWallPosts();
    }
    if (document.getElementById('messages-tab').classList.contains('active')) {
      loadConversations();
    }
  }
}, 5000);
