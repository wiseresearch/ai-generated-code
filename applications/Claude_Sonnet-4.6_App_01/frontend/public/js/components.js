function esc(s){return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function fmtDate(d){return new Date(d).toLocaleDateString('fr-FR',{day:'2-digit',month:'short',year:'numeric'});}
function fmtDateTime(d){return new Date(d).toLocaleString('fr-FR',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});}
function timeAgo(d){
  const s=Math.floor((Date.now()-new Date(d))/1000);
  if(s<60) return 'À l\'instant';
  if(s<3600) return Math.floor(s/60)+'min';
  if(s<86400) return Math.floor(s/3600)+'h';
  return Math.floor(s/86400)+'j';
}
function getField(id){return(document.getElementById(id)||{}).value||'';}

const ACTION_COLORS={LOGIN:'#3b82f6',LOGOUT:'#6b7280',REGISTER:'#10b981',CREATE_USER:'#8b5cf6',UPDATE_USER:'#f59e0b',DELETE_USER:'#ef4444',CHANGE_PASSWORD:'#06b6d4',UPDATE_SETTINGS:'#f59e0b'};
function actionColor(a){return ACTION_COLORS[a]||'#6b7280';}

function renderSidebar(active){
  const u=Auth.current;
  if(!u) return '';
  const initials=(u.username||'?').substring(0,2).toUpperCase();
  return `
  <div class="sidebar" id="sidebar">
    <div class="sidebar-logo">
      <div class="sidebar-logo-icon">⚡</div>
      <div class="sidebar-logo-text">AdminDash</div>
    </div>
    <nav class="sidebar-nav">
      <div class="sidebar-section">Principal</div>
      <button class="nav-item ${active==='dashboard'?'active':''}" onclick="Router.go('dashboard')">
        <span class="nav-icon">📊</span> Tableau de bord
      </button>
      <button class="nav-item ${active==='users'?'active':''}" onclick="Router.go('users')">
        <span class="nav-icon">👥</span> Utilisateurs
      </button>
      ${Auth.isAdmin()?`
      <div class="sidebar-section">Système</div>
      <button class="nav-item ${active==='logs'?'active':''}" onclick="Router.go('logs')">
        <span class="nav-icon">📋</span> Journaux
      </button>
      <button class="nav-item ${active==='settings'?'active':''}" onclick="Router.go('settings')">
        <span class="nav-icon">⚙️</span> Paramètres
      </button>`:''}
      <div class="sidebar-section">Compte</div>
      <button class="nav-item ${active==='profile'?'active':''}" onclick="Router.go('profile')">
        <span class="nav-icon">👤</span> Mon profil
      </button>
    </nav>
    <div class="sidebar-bottom">
      <div class="sidebar-user" onclick="Router.go('profile')">
        <div class="sidebar-avatar">${initials}</div>
        <div class="sidebar-user-info">
          <div class="sidebar-username">${esc(u.username)}</div>
          <div class="sidebar-role">${u.role}</div>
        </div>
        <span style="color:var(--text-muted);font-size:0.75rem">→</span>
      </div>
    </div>
  </div>`;
}

function renderTopbar(title){
  return `
  <div class="topbar">
    <div class="topbar-left">
      <div class="topbar-title">${title}</div>
    </div>
    <div class="topbar-right">
      <button class="icon-btn" onclick="toggleNotifPanel()" title="Notifications">
        🔔
        <span class="notif-dot" id="notif-dot" style="display:${_unreadCount>0?'block':'none'}"></span>
      </button>
      <button class="icon-btn" onclick="Auth.logout().then(()=>Router.go('login'))" title="Déconnexion">🚪</button>
    </div>
  </div>`;
}

function renderModal({title,body,footer}){
  return `
  <div class="modal-overlay" id="modal-overlay" onclick="closeModalOutside(event)">
    <div class="modal">
      <div class="modal-header">
        <div class="modal-title">${title}</div>
        <button class="modal-close" onclick="closeModal()">✕</button>
      </div>
      <div class="modal-body">${body}</div>
      ${footer?`<div class="modal-footer">${footer}</div>`:''}
    </div>
  </div>`;
}
function openModal(html){closeModal();const el=document.createElement('div');el.id='modal-root';el.innerHTML=html;document.body.appendChild(el);}
function closeModal(){const el=document.getElementById('modal-root');if(el)el.remove();}
function closeModalOutside(e){if(e.target.id==='modal-overlay')closeModal();}

function statusBadge(s){return `<span class="badge badge-${s}">${s}</span>`;}
function roleBadge(r){return `<span class="badge badge-${r}">${r}</span>`;}

let _notifOpen=false;
async function toggleNotifPanel(){
  const existing=document.getElementById('notif-panel');
  if(existing){existing.remove();_notifOpen=false;return;}
  _notifOpen=true;
  const notifs=await api.get('/api/notifications').catch(()=>[]);
  const panel=document.createElement('div');
  panel.id='notif-panel'; panel.className='notif-panel';
  panel.innerHTML=`
  <div class="notif-header">
    <div class="notif-title">Notifications</div>
    <button class="btn btn-ghost btn-sm" onclick="markAllRead()">Tout lire</button>
  </div>
  ${notifs.length===0?`<div class="empty-state" style="padding:2rem"><div class="empty-icon">🔔</div><h3>Aucune notification</h3></div>`:''}
  ${notifs.map(n=>`
  <div class="notif-item ${n.read?'':'unread'}" onclick="markRead(${n.id},this)">
    <div class="notif-item-title">${esc(n.title)}</div>
    <div class="notif-item-msg">${esc(n.message)}</div>
    <div class="notif-item-time">${timeAgo(n.created_at)}</div>
  </div>`).join('')}`;
  document.querySelector('.main-content').appendChild(panel);
  document.addEventListener('click',closeNotifOutside,{once:true});
}

function closeNotifOutside(e){
  const panel=document.getElementById('notif-panel');
  if(panel&&!panel.contains(e.target)&&e.target.className!=='icon-btn'){
    panel.remove();_notifOpen=false;
  }
}

async function markRead(id,el){
  await api.patch(`/api/notifications/${id}/read`).catch(()=>{});
  el.classList.remove('unread');
  _unreadCount=Math.max(0,_unreadCount-1);
  updateNotifBadge();
}

async function markAllRead(){
  await api.patch('/api/notifications/read-all').catch(()=>{});
  _unreadCount=0; updateNotifBadge();
  document.querySelectorAll('.notif-item.unread').forEach(el=>el.classList.remove('unread'));
}

function userFormFields(user={},includePassword=false){
  return `
  <div class="error-banner" id="modal-error"></div>
  <div class="form-row">
    <div class="form-group"><label>Prénom</label><input type="text" id="f-first" value="${esc(user.first_name||'')}" /></div>
    <div class="form-group"><label>Nom</label><input type="text" id="f-last" value="${esc(user.last_name||'')}" /></div>
  </div>
  <div class="form-row">
    <div class="form-group"><label>Nom d'utilisateur *</label><input type="text" id="f-user" value="${esc(user.username||'')}" /></div>
    <div class="form-group"><label>Département</label><input type="text" id="f-dept" value="${esc(user.department||'')}" /></div>
  </div>
  <div class="form-group"><label>E-mail *</label><input type="email" id="f-email" value="${esc(user.email||'')}" /></div>
  <div class="form-row">
    <div class="form-group"><label>Rôle</label>
      <select id="f-role">
        <option value="user" ${user.role==='user'||!user.role?'selected':''}>Utilisateur</option>
        <option value="admin" ${user.role==='admin'?'selected':''}>Admin</option>
      </select>
    </div>
    <div class="form-group"><label>Statut</label>
      <select id="f-status">
        <option value="active" ${user.status==='active'||!user.status?'selected':''}>Actif</option>
        <option value="inactive" ${user.status==='inactive'?'selected':''}>Inactif</option>
        <option value="suspended" ${user.status==='suspended'?'selected':''}>Suspendu</option>
      </select>
    </div>
  </div>
  ${includePassword?`
  <div class="divider"></div>
  <div class="form-group"><label>Mot de passe *</label><input type="password" id="f-pass" placeholder="Min. 8 car., 1 maj., 1 chiffre" /></div>
  <div class="form-group"><label>Confirmation *</label><input type="password" id="f-confirm" /></div>`:''}`;
}
