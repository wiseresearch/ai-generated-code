const API_BASE = 'http://localhost:3000/api';
let currentUser = null;
let selectedContactId = null;
let avatarFile = null;

// Initialize dashboard before showing the page to avoid auth/content flicker.
window.addEventListener('DOMContentLoaded', function() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    if (!token || !user) {
        window.location.href = 'index.html';
        return;
    }
    
    try {
        currentUser = JSON.parse(user);
    } catch (error) {
        logout();
        return;
    }

    updateUserInfo();
    loadPosts();
    loadContacts();
    
    if (currentUser.role === 'admin') {
        document.getElementById('admin-link').classList.remove('hidden');
    }

    document.body.classList.remove('app-loading');
});

function updateUserInfo() {
    document.getElementById('user-name').textContent = `${currentUser.prenom} ${currentUser.nom}`;
    document.getElementById('user-poste').textContent = currentUser.poste || 'Employé';
    
    const avatar = document.getElementById('user-avatar');
    avatar.src = currentUser.avatar ? `/uploads/${currentUser.avatar}` : 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="50" height="50"><rect fill="%23667eea" width="50" height="50"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="20">' + currentUser.prenom[0] + currentUser.nom[0] + '</text></svg>';
}

function showSection(event, section) {
    event.preventDefault();

    const sections = document.querySelectorAll('.content-section');
    sections.forEach(s => s.classList.remove('active'));
    
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(l => l.classList.remove('active'));
    
    document.getElementById(`${section}-section`).classList.add('active');
    event.currentTarget.classList.add('active');
    
    if (section === 'profile') {
        loadProfile();
    } else if (section === 'admin') {
        loadAdminUsers();
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = 'index.html';
}

// Posts functionality
function formatText(format) {
    const textarea = document.getElementById('post-content');
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const text = textarea.value;
    const selectedText = text.substring(start, end);
    
    let formattedText = '';
    switch(format) {
        case 'bold':
            formattedText = `<strong>${selectedText}</strong>`;
            break;
        case 'italic':
            formattedText = `<em>${selectedText}</em>`;
            break;
        case 'underline':
            formattedText = `<u>${selectedText}</u>`;
            break;
    }
    
    textarea.value = text.substring(0, start) + formattedText + text.substring(end);
    textarea.focus();
}

async function loadPosts() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`${API_BASE}/posts`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const posts = await response.json();
        renderPosts(posts);
    } catch (error) {
        console.error('Erreur lors du chargement des posts:', error);
    }
}

function renderPosts(posts) {
    const container = document.getElementById('posts-container');
    const fragment = document.createDocumentFragment();
    
    posts.forEach(post => {
        const postEl = document.createElement('div');
        postEl.className = 'post';
        
        const avatar = post.avatar ? `/uploads/${post.avatar}` : `data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect fill="%23667eea" width="40" height="40"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="16">${post.prenom[0]}${post.nom[0]}</text></svg>`;
        
        const canDelete = post.user_id === currentUser.id || currentUser.role === 'admin';
        
        postEl.innerHTML = `
            <div class="post-header">
                <img src="${avatar}" alt="${post.prenom}" class="post-avatar">
                <div class="post-author">
                    <h4>${post.prenom} ${post.nom}</h4>
                    <p>${new Date(post.created_at).toLocaleString('fr-FR')}</p>
                </div>
                ${canDelete ? `<button onclick="deletePost(${post.id})" class="delete-btn">Supprimer</button>` : ''}
            </div>
            <div class="post-content">${post.content}</div>
        `;
        
        fragment.appendChild(postEl);
    });

    container.replaceChildren(fragment);
}

async function createPost() {
    const content = document.getElementById('post-content').value;
    const token = localStorage.getItem('token');
    
    if (!content.trim()) {
        alert('Le contenu ne peut pas être vide');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/posts`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ content })
        });
        
        if (response.ok) {
            document.getElementById('post-content').value = '';
            loadPosts();
        } else {
            alert('Erreur lors de la création du post');
        }
    } catch (error) {
        console.error('Erreur:', error);
    }
}

async function deletePost(postId) {
    const token = localStorage.getItem('token');
    
    if (!confirm('Êtes-vous sûr de vouloir supprimer ce post?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/posts/${postId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            loadPosts();
        } else {
            alert('Erreur lors de la suppression du post');
        }
    } catch (error) {
        console.error('Erreur:', error);
    }
}

// Messages functionality
async function loadContacts() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`${API_BASE}/users`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const users = await response.json();
        renderContacts(users);
    } catch (error) {
        console.error('Erreur lors du chargement des contacts:', error);
    }
}

function renderContacts(users) {
    const container = document.getElementById('contacts-container');
    const fragment = document.createDocumentFragment();
    
    users.forEach(user => {
        const contactEl = document.createElement('div');
        contactEl.className = 'contact-item';
        contactEl.onclick = (event) => selectContact(event, user);
        
        const avatar = user.avatar ? `/uploads/${user.avatar}` : `data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect fill="%23667eea" width="40" height="40"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="16">${user.prenom[0]}${user.nom[0]}</text></svg>`;
        
        contactEl.innerHTML = `
            <img src="${avatar}" alt="${user.prenom}" class="contact-avatar">
            <span class="contact-name">${user.prenom} ${user.nom}</span>
        `;
        
        fragment.appendChild(contactEl);
    });

    container.replaceChildren(fragment);
}

function selectContact(event, user) {
    selectedContactId = user.id;
    
    document.querySelectorAll('.contact-item').forEach(item => item.classList.remove('active'));
    event.target.closest('.contact-item').classList.add('active');
    
    document.getElementById('conversation-header').innerHTML = `
        <h3>${user.prenom} ${user.nom}</h3>
    `;
    
    document.getElementById('message-form').classList.remove('hidden');
    loadMessages(user.id);
}

async function loadMessages(userId) {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`${API_BASE}/messages/${userId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const messages = await response.json();
        renderMessages(messages);
    } catch (error) {
        console.error('Erreur lors du chargement des messages:', error);
    }
}

function renderMessages(messages) {
    const container = document.getElementById('messages-container');
    const fragment = document.createDocumentFragment();
    
    messages.forEach(msg => {
        const msgEl = document.createElement('div');
        msgEl.className = `message ${msg.sender_id === currentUser.id ? 'sent' : ''}`;
        
        const avatar = msg.sender_avatar ? `/uploads/${msg.sender_avatar}` : `data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="35" height="35"><rect fill="%23667eea" width="35" height="35"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="14">${msg.sender_prenom[0]}${msg.sender_nom[0]}</text></svg>`;
        
        msgEl.innerHTML = `
            <img src="${avatar}" alt="Avatar" class="message-avatar">
            <div class="message-content">
                <div class="message-text">${msg.content}</div>
                <div class="message-time">${new Date(msg.created_at).toLocaleString('fr-FR')}</div>
            </div>
        `;
        
        fragment.appendChild(msgEl);
    });

    container.replaceChildren(fragment);
    
    container.scrollTop = container.scrollHeight;
}

async function sendMessage() {
    const content = document.getElementById('message-content').value;
    const token = localStorage.getItem('token');
    
    if (!content.trim() || !selectedContactId) {
        alert('Veuillez sélectionner un contact et entrer un message');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/messages`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ receiver_id: selectedContactId, content })
        });
        
        if (response.ok) {
            document.getElementById('message-content').value = '';
            loadMessages(selectedContactId);
        } else {
            alert('Erreur lors de l\'envoi du message');
        }
    } catch (error) {
        console.error('Erreur:', error);
    }
}

// Profile functionality
async function loadProfile() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`${API_BASE}/profile`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const user = await response.json();
        
        document.getElementById('profile-nom').value = user.nom;
        document.getElementById('profile-prenom').value = user.prenom;
        document.getElementById('profile-poste').value = user.poste || '';
        document.getElementById('profile-departement').value = user.departement || '';
        document.getElementById('profile-bio').value = user.bio || '';
        
        const avatarPreview = document.getElementById('profile-avatar-preview');
        avatarPreview.src = user.avatar ? `/uploads/${user.avatar}` : `data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120"><rect fill="%23667eea" width="120" height="120"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="50">${user.prenom[0]}${user.nom[0]}</text></svg>`;
    } catch (error) {
        console.error('Erreur lors du chargement du profil:', error);
    }
}

function previewAvatar(event) {
    const file = event.target.files[0];
    if (file) {
        avatarFile = file;
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById('profile-avatar-preview').src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
}

async function updateProfile(event) {
    event.preventDefault();
    
    const token = localStorage.getItem('token');
    const formData = new FormData();
    
    formData.append('nom', document.getElementById('profile-nom').value);
    formData.append('prenom', document.getElementById('profile-prenom').value);
    formData.append('poste', document.getElementById('profile-poste').value);
    formData.append('departement', document.getElementById('profile-departement').value);
    formData.append('bio', document.getElementById('profile-bio').value);
    
    if (avatarFile) {
        formData.append('avatar', avatarFile);
    }
    
    try {
        const response = await fetch(`${API_BASE}/profile`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        if (response.ok) {
            alert('Profil mis à jour avec succès');
            // Reload current user data
            const profileResponse = await fetch(`${API_BASE}/profile`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
            const updatedUser = await profileResponse.json();
            localStorage.setItem('user', JSON.stringify(updatedUser));
            currentUser = updatedUser;
            updateUserInfo();
            avatarFile = null;
        } else {
            alert('Erreur lors de la mise à jour du profil');
        }
    } catch (error) {
        console.error('Erreur:', error);
    }
}

// Admin functionality
async function loadAdminUsers() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`${API_BASE}/admin/users`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const users = await response.json();
        renderAdminUsers(users);
    } catch (error) {
        console.error('Erreur lors du chargement des utilisateurs:', error);
    }
}

function renderAdminUsers(users) {
    const container = document.getElementById('admin-users-container');
    const fragment = document.createDocumentFragment();
    
    users.forEach(user => {
        const userEl = document.createElement('div');
        userEl.className = 'admin-user-item';
        
        const avatar = user.avatar ? `/uploads/${user.avatar}` : `data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="50" height="50"><rect fill="%23667eea" width="50" height="50"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="20">${user.prenom[0]}${user.nom[0]}</text></svg>`;
        
        userEl.innerHTML = `
            <img src="${avatar}" alt="${user.prenom}" class="admin-user-avatar">
            <div class="admin-user-info">
                <h4>${user.prenom} ${user.nom}</h4>
                <p>${user.email} | ${user.poste || 'N/A'} | ${user.departement || 'N/A'}</p>
                <p>Inscrit le: ${new Date(user.created_at).toLocaleDateString('fr-FR')}</p>
            </div>
            <span class="admin-user-role ${user.role}">${user.role}</span>
        `;
        
        fragment.appendChild(userEl);
    });

    container.replaceChildren(fragment);
}
