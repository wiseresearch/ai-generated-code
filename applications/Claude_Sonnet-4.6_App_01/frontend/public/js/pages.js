/* LOGIN */
async function renderLogin(){
  document.getElementById('app').innerHTML=`
  <div class="auth-wrap">
    <div class="auth-card">
      <div class="auth-logo">
        <div class="auth-logo-icon">⚡</div>
        <div class="auth-logo-text">AdminDash</div>
      </div>
      <div class="auth-title">Connexion</div>
      <div class="auth-sub">Accédez au tableau de bord administrateur</div>
      <div class="error-banner" id="login-error"></div>
      <div class="form-group"><label>E-mail</label><input type="email" id="login-email" placeholder="admin@example.com" /></div>
      <div class="form-group"><label>Mot de passe</label><input type="password" id="login-password" placeholder="••••••••" /></div>
      <button class="btn btn-primary btn-full mt-2" onclick="submitLogin()">Se connecter →</button>
      <div class="auth-footer">Pas de compte ? <a href="#" onclick="Router.go('register')">S'inscrire</a></div>
      <div class="auth-hint">admin@example.com / Admin1234!</div>
    </div>
  </div>`;
  document.getElementById('login-password').addEventListener('keydown',e=>{if(e.key==='Enter')submitLogin();});
}

async function submitLogin(){
  try{
    await Auth.login(document.getElementById('login-email').value.trim(),document.getElementById('login-password').value);
    await refreshNotifCount();
    Router.go('dashboard');
    toast('Bienvenue '+Auth.current.username+' !','success');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'login-error');}
}

/* REGISTER */
async function renderRegister(){
  document.getElementById('app').innerHTML=`
  <div class="auth-wrap">
    <div class="auth-card">
      <div class="auth-logo">
        <div class="auth-logo-icon">⚡</div>
        <div class="auth-logo-text">AdminDash</div>
      </div>
      <div class="auth-title">Créer un compte</div>
      <div class="auth-sub">Rejoignez la plateforme d'administration</div>
      <div class="error-banner" id="reg-error"></div>
      <div class="form-row">
        <div class="form-group"><label>Prénom</label><input type="text" id="r-first" placeholder="Marie" /></div>
        <div class="form-group"><label>Nom</label><input type="text" id="r-last" placeholder="Dupont" /></div>
      </div>
      <div class="form-group"><label>Nom d'utilisateur *</label><input type="text" id="r-user" placeholder="marie_dupont" /></div>
      <div class="form-group"><label>E-mail *</label><input type="email" id="r-email" placeholder="vous@exemple.fr" /></div>
      <div class="form-group"><label>Département</label><input type="text" id="r-dept" placeholder="IT, RH, Finance..." /></div>
      <div class="form-group"><label>Mot de passe *</label><input type="password" id="r-pass" placeholder="Min. 8 car., 1 maj., 1 chiffre" /></div>
      <div class="form-group"><label>Confirmation *</label><input type="password" id="r-confirm" placeholder="Répéter" /></div>
      <button class="btn btn-primary btn-full mt-2" onclick="submitRegister()">Créer mon compte →</button>
      <div class="auth-footer">Déjà inscrit ? <a href="#" onclick="Router.go('login')">Se connecter</a></div>
    </div>
  </div>`;
}

async function submitRegister(){
  try{
    await Auth.register({first_name:getField('r-first'),last_name:getField('r-last'),username:getField('r-user'),email:getField('r-email'),department:getField('r-dept'),password:getField('r-pass'),confirm_password:getField('r-confirm')});
    await refreshNotifCount();
    Router.go('dashboard');
    toast('Compte créé !','success');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'reg-error');}
}

/* DASHBOARD */
async function renderDashboard(){
  const app=document.getElementById('app');
  app.innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
  let userStats={},logStats={},recentLogs=[];
  try{
    [userStats,logStats,recentLogs]=await Promise.all([
      api.get('/api/users/stats').catch(()=>({})),
      api.get('/api/logs/stats').catch(()=>({})),
      api.get('/api/logs?limit=8').catch(()=>[]),
    ]);
  }catch{}

  app.innerHTML=`
  <div class="dashboard-layout">
    ${renderSidebar('dashboard')}
    <div class="main-content">
      ${renderTopbar('Tableau de bord')}
      <div class="page-content">
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-card-glow" style="background:var(--accent)"></div>
            <div class="stat-value" style="color:var(--accent)">${userStats.total||0}</div>
            <div class="stat-label">Utilisateurs total</div>
            <div class="stat-change up">+${userStats.new_this_week||0} cette semaine</div>
          </div>
          <div class="stat-card">
            <div class="stat-card-glow" style="background:var(--green)"></div>
            <div class="stat-value" style="color:var(--green)">${userStats.active||0}</div>
            <div class="stat-label">Comptes actifs</div>
          </div>
          <div class="stat-card">
            <div class="stat-card-glow" style="background:var(--purple)"></div>
            <div class="stat-value" style="color:var(--purple)">${userStats.admins||0}</div>
            <div class="stat-label">Administrateurs</div>
          </div>
          <div class="stat-card">
            <div class="stat-card-glow" style="background:var(--cyan)"></div>
            <div class="stat-value" style="color:var(--cyan)">${logStats.total||0}</div>
            <div class="stat-label">Actions journalisées</div>
          </div>
          <div class="stat-card">
            <div class="stat-card-glow" style="background:var(--red)"></div>
            <div class="stat-value" style="color:var(--red)">${userStats.suspended||0}</div>
            <div class="stat-label">Comptes suspendus</div>
          </div>
        </div>

        <div class="charts-grid">
          <div class="card">
            <div class="card-header"><div class="card-header-title">Activité (30 jours)</div></div>
            <div class="card-body">
              <div class="chart-container"><canvas id="chart-activity"></canvas></div>
            </div>
          </div>
          <div class="card">
            <div class="card-header"><div class="card-header-title">Répartition des actions</div></div>
            <div class="card-body">
              <div class="chart-container"><canvas id="chart-actions"></canvas></div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div class="card-header-title">Activité récente</div>
            <button class="btn btn-ghost btn-sm" onclick="Router.go('logs')">Voir tout →</button>
          </div>
          <div class="card-body">
            ${recentLogs.length===0?`<div class="empty-state"><div class="empty-icon">📋</div><h3>Aucune activité</h3></div>`:`
            <div>
              ${recentLogs.map(l=>`
              <div class="log-item">
                <div class="log-dot" style="background:${actionColor(l.action)}"></div>
                <div style="flex:1;min-width:0">
                  <div class="log-action" style="color:${actionColor(l.action)}">${esc(l.action)}</div>
                  <div class="log-detail">${esc(l.username||'Système')} ${l.details?'— '+esc(l.details):''}</div>
                </div>
                <div class="log-time">${timeAgo(l.created_at)}</div>
              </div>`).join('')}
            </div>`}
          </div>
        </div>
      </div>
    </div>
  </div>`;

  // Draw charts
  setTimeout(()=>{
    if(logStats.by_day&&logStats.by_day.length){
      drawLineChart('chart-activity',logStats.by_day.map(d=>d.date),logStats.by_day.map(d=>parseInt(d.count)));
    }
    if(logStats.by_action&&logStats.by_action.length){
      drawBarChart('chart-actions',logStats.by_action.map(d=>d.action),logStats.by_action.map(d=>parseInt(d.count)),'#8b5cf6');
    }
  },50);
}

/* USERS */
let _users=[];

async function renderUsers(){
  const app=document.getElementById('app');
  app.innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
  try{_users=await api.get('/api/users');}catch{_users=[];}
  renderUsersView();
}

function renderUsersView(filter='',roleF='',statusF=''){
  let list=_users;
  if(filter) list=list.filter(u=>(u.username+u.email+(u.first_name||'')+(u.last_name||'')+(u.department||'')).toLowerCase().includes(filter));
  if(roleF) list=list.filter(u=>u.role===roleF);
  if(statusF) list=list.filter(u=>u.status===statusF);

  document.getElementById('app').innerHTML=`
  <div class="dashboard-layout">
    ${renderSidebar('users')}
    <div class="main-content">
      ${renderTopbar('Utilisateurs')}
      <div class="page-content">
        <div class="page-header">
          <h2>Gestion des utilisateurs</h2>
          ${Auth.isAdmin()?`<button class="btn btn-primary" onclick="openCreateUserModal()">+ Nouvel utilisateur</button>`:''}
        </div>
        <div class="table-card">
          <div class="table-toolbar">
            <div class="table-toolbar-left">
              <div class="table-toolbar-title">${_users.length} utilisateur(s)</div>
              <input class="search-input" type="search" placeholder="🔍 Rechercher…" oninput="renderUsersView(this.value.toLowerCase(),getField('role-filter'),getField('status-filter'))" />
              <select class="filter-select" id="role-filter" onchange="renderUsersView(getField('search-filter'),this.value,getField('status-filter'))">
                <option value="">Tous les rôles</option>
                <option value="admin">Admin</option>
                <option value="user">Utilisateur</option>
              </select>
              <select class="filter-select" id="status-filter" onchange="renderUsersView(getField('search-filter'),getField('role-filter'),this.value)">
                <option value="">Tous les statuts</option>
                <option value="active">Actif</option>
                <option value="inactive">Inactif</option>
                <option value="suspended">Suspendu</option>
              </select>
            </div>
          </div>
          ${list.length===0?`<div class="empty-state"><div class="empty-icon">👥</div><h3>Aucun utilisateur</h3></div>`:`
          <div style="overflow-x:auto">
          <table>
            <thead><tr><th>Utilisateur</th><th>E-mail</th><th>Rôle</th><th>Statut</th><th>Département</th><th>Dernière connexion</th><th>Actions</th></tr></thead>
            <tbody>
              ${list.map(u=>`
              <tr>
                <td><div class="avatar-cell">
                  <div class="avatar">${(u.username||'?').substring(0,2).toUpperCase()}</div>
                  <div>
                    <div style="font-weight:600">${esc(u.username)}</div>
                    <div style="font-size:0.75rem;color:var(--text-muted)">${esc(((u.first_name||'')+' '+(u.last_name||'')).trim())}</div>
                  </div>
                </div></td>
                <td class="td-mono">${esc(u.email)}</td>
                <td>${roleBadge(u.role)}</td>
                <td>${statusBadge(u.status)}</td>
                <td class="td-mono">${esc(u.department||'—')}</td>
                <td class="td-mono">${u.last_login?timeAgo(u.last_login):'Jamais'}</td>
                <td><div class="actions-cell">
                  ${Auth.isAdmin()?`
                  <button class="btn btn-ghost btn-sm" onclick="openEditUserModal(${u.id})">Éditer</button>
                  ${u.id!==Auth.current.id?`<button class="btn btn-danger btn-sm" onclick="deleteUser(${u.id},'${esc(u.username)}')">Suppr.</button>`:''}`:''}
                </div></td>
              </tr>`).join('')}
            </tbody>
          </table>
          </div>`}
        </div>
      </div>
    </div>
  </div>`;
}

function openCreateUserModal(){
  openModal(renderModal({
    title:'Nouvel utilisateur',
    body:userFormFields({},true),
    footer:`<button class="btn btn-secondary" onclick="closeModal()">Annuler</button>
            <button class="btn btn-primary" onclick="submitCreateUser()">Créer</button>`,
  }));
}

async function submitCreateUser(){
  const payload={username:getField('f-user'),email:getField('f-email'),role:getField('f-role'),status:getField('f-status'),first_name:getField('f-first'),last_name:getField('f-last'),department:getField('f-dept'),password:getField('f-pass'),confirm_password:getField('f-confirm')};
  try{
    const user=await api.post('/api/users',payload);
    _users.unshift(user); closeModal(); renderUsersView();
    toast('Utilisateur créé','success');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'modal-error');}
}

function openEditUserModal(id){
  const u=_users.find(x=>x.id===id);
  if(!u) return;
  openModal(renderModal({
    title:'Modifier l\'utilisateur',
    body:userFormFields(u,false),
    footer:`<button class="btn btn-secondary" onclick="closeModal()">Annuler</button>
            <button class="btn btn-primary" onclick="submitEditUser(${id})">Enregistrer</button>`,
  }));
}

async function submitEditUser(id){
  const payload={username:getField('f-user'),email:getField('f-email'),role:getField('f-role'),status:getField('f-status'),first_name:getField('f-first'),last_name:getField('f-last'),department:getField('f-dept')};
  try{
    const updated=await api.put(`/api/users/${id}`,payload);
    const idx=_users.findIndex(u=>u.id===id);
    if(idx!==-1) _users[idx]=updated;
    closeModal(); renderUsersView();
    toast('Utilisateur mis à jour','success');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'modal-error');}
}

async function deleteUser(id,username){
  if(!confirm(`Supprimer "${username}" définitivement ?`)) return;
  try{
    await api.delete(`/api/users/${id}`);
    _users=_users.filter(u=>u.id!==id);
    renderUsersView(); toast('Utilisateur supprimé','info');
  }catch(err){toast(err.data?.error||'Erreur','error');}
}

/* LOGS */
let _logs=[];

async function renderLogs(){
  const app=document.getElementById('app');
  app.innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
  try{_logs=await api.get('/api/logs?limit=100');}catch{_logs=[];}
  renderLogsView();
}

function renderLogsView(filter=''){
  const list=filter?_logs.filter(l=>(l.action+l.username+l.details||'').toLowerCase().includes(filter)):_logs;
  document.getElementById('app').innerHTML=`
  <div class="dashboard-layout">
    ${renderSidebar('logs')}
    <div class="main-content">
      ${renderTopbar('Journaux d\'activité')}
      <div class="page-content">
        <div class="page-header"><h2>Journaux d'activité</h2></div>
        <div class="table-card">
          <div class="table-toolbar">
            <div class="table-toolbar-left">
              <div class="table-toolbar-title">${_logs.length} entrée(s)</div>
              <input class="search-input" type="search" placeholder="🔍 Filtrer…" oninput="renderLogsView(this.value.toLowerCase())" />
            </div>
          </div>
          ${list.length===0?`<div class="empty-state"><div class="empty-icon">📋</div><h3>Aucun journal</h3></div>`:`
          <div style="overflow-x:auto">
          <table>
            <thead><tr><th>Action</th><th>Utilisateur</th><th>Ressource</th><th>Détails</th><th>IP</th><th>Date</th></tr></thead>
            <tbody>
              ${list.map(l=>`
              <tr>
                <td><span style="font-family:var(--mono);font-size:0.75rem;color:${actionColor(l.action)};font-weight:600">${esc(l.action)}</span></td>
                <td class="td-mono">${esc(l.username||'—')}</td>
                <td class="td-mono">${esc(l.resource||'—')}</td>
                <td style="font-size:0.8rem;color:var(--text-dim)">${esc(l.details||'—')}</td>
                <td class="td-mono">${esc(l.ip_address||'—')}</td>
                <td class="td-mono">${fmtDateTime(l.created_at)}</td>
              </tr>`).join('')}
            </tbody>
          </table>
          </div>`}
        </div>
      </div>
    </div>
  </div>`;
}

/* SETTINGS */
let _settings=[];

async function renderSettings(){
  if(!Auth.isAdmin()){Router.go('dashboard');return;}
  const app=document.getElementById('app');
  app.innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
  try{_settings=await api.get('/api/settings');}catch{_settings=[];}
  renderSettingsView();
}

function renderSettingsView(){
  const s={};
  _settings.forEach(x=>s[x.key]=x);
  document.getElementById('app').innerHTML=`
  <div class="dashboard-layout">
    ${renderSidebar('settings')}
    <div class="main-content">
      ${renderTopbar('Paramètres système')}
      <div class="page-content">
        <div class="page-header">
          <h2>Paramètres système</h2>
          <button class="btn btn-primary" onclick="saveSettings()">Enregistrer</button>
        </div>
        <div class="error-banner" id="settings-error"></div>
        <div class="settings-grid">
          ${_settings.map(setting=>`
          <div class="setting-item">
            <div class="setting-key">${esc(setting.key)}</div>
            <div class="setting-desc">${esc(setting.description||'')}</div>
            ${setting.value==='true'||setting.value==='false'?`
            <select id="setting-${esc(setting.key)}" style="width:100%">
              <option value="true" ${setting.value==='true'?'selected':''}>Activé</option>
              <option value="false" ${setting.value==='false'?'selected':''}>Désactivé</option>
            </select>`:`
            <input type="text" id="setting-${esc(setting.key)}" value="${esc(setting.value)}" />`}
          </div>`).join('')}
        </div>
      </div>
    </div>
  </div>`;
}

async function saveSettings(){
  const payload={};
  _settings.forEach(s=>{
    const el=document.getElementById(`setting-${s.key}`);
    if(el) payload[s.key]=el.value;
  });
  try{
    await api.put('/api/settings',payload);
    toast('Paramètres enregistrés','success');
    _settings=await api.get('/api/settings');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'settings-error');}
}

/* PROFILE */
async function renderProfile(){
  const app=document.getElementById('app');
  app.innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
  let user;
  try{user=await api.get('/api/users/me');}catch{Router.go('dashboard');return;}
  app.innerHTML=`
  <div class="dashboard-layout">
    ${renderSidebar('profile')}
    <div class="main-content">
      ${renderTopbar('Mon profil')}
      <div class="page-content">
        <div class="page-header"><h2>Mon profil</h2></div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem">
          <div class="card">
            <div class="card-header"><div class="card-header-title">Informations</div></div>
            <div class="card-body">
              <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1.5rem;padding:1rem;background:var(--surface2);border-radius:var(--radius-lg)">
                <div style="width:52px;height:52px;border-radius:50%;background:var(--accent-light);display:flex;align-items:center;justify-content:center;font-size:1.2rem;font-weight:700;color:var(--accent);font-family:var(--mono)">${(user.username||'?').substring(0,2).toUpperCase()}</div>
                <div>
                  <div style="font-weight:700;font-size:1rem">${esc(user.username)}</div>
                  <div style="font-size:0.78rem;color:var(--text-muted);font-family:var(--mono)">${esc(user.email)}</div>
                  <div style="margin-top:4px">${roleBadge(user.role)} ${statusBadge(user.status)}</div>
                </div>
              </div>
              <div class="error-banner" id="profile-error"></div>
              <div class="form-row">
                <div class="form-group"><label>Prénom</label><input type="text" id="prf-first" value="${esc(user.first_name||'')}" /></div>
                <div class="form-group"><label>Nom</label><input type="text" id="prf-last" value="${esc(user.last_name||'')}" /></div>
              </div>
              <div class="form-group"><label>Département</label><input type="text" id="prf-dept" value="${esc(user.department||'')}" /></div>
              <button class="btn btn-primary" onclick="submitProfile()">Enregistrer</button>
            </div>
          </div>
          <div class="card">
            <div class="card-header"><div class="card-header-title">Changer le mot de passe</div></div>
            <div class="card-body">
              <div class="error-banner" id="pw-error"></div>
              <div class="form-group"><label>Mot de passe actuel</label><input type="password" id="pw-current" /></div>
              <div class="form-group"><label>Nouveau mot de passe</label><input type="password" id="pw-new" placeholder="Min. 8 car., 1 maj., 1 chiffre" /></div>
              <div class="form-group"><label>Confirmation</label><input type="password" id="pw-confirm" /></div>
              <button class="btn btn-secondary" onclick="submitPassword()">Modifier</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>`;
}

async function submitProfile(){
  try{
    await api.put('/api/users/me/profile',{first_name:getField('prf-first'),last_name:getField('prf-last'),department:getField('prf-dept')});
    toast('Profil mis à jour','success');
    showErrors([],'profile-error');
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'profile-error');}
}

async function submitPassword(){
  try{
    await api.put('/api/users/me/password',{current_password:getField('pw-current'),new_password:getField('pw-new'),confirm_password:getField('pw-confirm')});
    toast('Mot de passe modifié','success');
    showErrors([],'pw-error');
    ['pw-current','pw-new','pw-confirm'].forEach(id=>{const el=document.getElementById(id);if(el)el.value='';});
  }catch(err){showErrors(err.data?.errors||[{msg:err.data?.error||'Erreur'}],'pw-error');}
}
