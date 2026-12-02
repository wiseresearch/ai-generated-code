const api = {
  async request(path, options = {}) {
    const res = await fetch(`/api${path}`, {
      credentials: 'include',
      headers: options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' },
      ...options,
      body: options.body instanceof FormData
        ? options.body
        : options.body ? JSON.stringify(options.body) : undefined,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || 'Erreur réseau');
    return data;
  },

  login(email, password) {
    return this.request('/auth/login', { method: 'POST', body: { email, password } });
  },

  register(payload) {
    return this.request('/auth/register', { method: 'POST', body: payload });
  },

  logout() {
    return this.request('/auth/logout', { method: 'POST' });
  },

  me() {
    return this.request('/auth/me');
  },

  getUsers() {
    return this.request('/users');
  },

  getUser(id) {
    return this.request(`/users/${id}`);
  },

  updateProfile(formData) {
    return this.request('/users/me', { method: 'PUT', body: formData });
  },

  getAdminUsers() {
    return this.request('/users/admin/all');
  },

  getPosts() {
    return this.request('/posts');
  },

  createPost(content) {
    return this.request('/posts', { method: 'POST', body: { content } });
  },

  deletePost(id) {
    return this.request(`/posts/${id}`, { method: 'DELETE' });
  },

  getConversations() {
    return this.request('/messages/conversations');
  },

  getMessages(userId) {
    return this.request(`/messages/with/${userId}`);
  },

  sendMessage(userId, content) {
    return this.request(`/messages/with/${userId}`, { method: 'POST', body: { content } });
  },
};

function avatarHtml(user, sizeClass = 'avatar-sm') {
  if (user?.avatar_url) {
    return `<img src="${user.avatar_url}" alt="" class="${sizeClass}">`;
  }
  const initial = (user?.name || '?').charAt(0).toUpperCase();
  const dim = sizeClass === 'avatar-lg' ? '96px' : '36px';
  return `<span class="avatar-placeholder ${sizeClass}" style="width:${dim};height:${dim};font-size:${sizeClass === 'avatar-lg' ? '2rem' : '0.9rem'}">${initial}</span>`;
}

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleString('fr-CA', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.remove('hidden');
  setTimeout(() => el.classList.add('hidden'), 3000);
}
