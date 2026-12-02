const Router={
  current:null,
  routes:{login:renderLogin,register:renderRegister,dashboard:renderDashboard,users:renderUsers,logs:renderLogs,settings:renderSettings,profile:renderProfile},
  async go(page){Router.current=page;window.location.hash=page;await Router.render(page);},
  async render(page){const fn=Router.routes[page];if(fn)await fn();},
  async init(){
    document.getElementById('app').innerHTML=`<div class="loading-page"><div class="spinner"></div></div>`;
    await Auth.load();
    if(Auth.current) await refreshNotifCount();
    const hash=window.location.hash.replace('#','');
    const pub=['login','register'];
    const priv=['dashboard','users','logs','settings','profile'];
    if(!Auth.current) Router.go(pub.includes(hash)?hash:'login');
    else Router.go(priv.includes(hash)?hash:'dashboard');
  }
};

window.addEventListener('hashchange',()=>{
  const page=window.location.hash.replace('#','');
  Router.current=page;
  if(!Auth.current&&!['login','register'].includes(page)) Router.go('login');
  else if(Auth.current&&['login','register'].includes(page)) Router.go('dashboard');
  else Router.render(page);
});

Router.init();
