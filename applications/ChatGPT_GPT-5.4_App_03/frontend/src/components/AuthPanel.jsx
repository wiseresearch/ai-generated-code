import { useState } from 'react';

const initialState = {
  fullName: '',
  email: '',
  password: '',
};

export default function AuthPanel({ onLogin, onRegister, loading }) {
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState(initialState);

  const submit = async (event) => {
    event.preventDefault();

    if (mode === 'login') {
      await onLogin({ email: form.email, password: form.password });
      return;
    }

    await onRegister(form);
  };

  return (
    <section className="auth-card">
      <div>
        <p className="eyebrow">Acces securise</p>
        <h2>{mode === 'login' ? 'Connexion' : 'Creer un compte'}</h2>
        <p className="muted">
          Connectez-vous pour reserver une salle, gerer vos reservations et synchroniser votre agenda externe.
        </p>
      </div>

      <div className="toggle-row">
        <button className={mode === 'login' ? 'active' : ''} onClick={() => setMode('login')} type="button">
          Connexion
        </button>
        <button className={mode === 'register' ? 'active' : ''} onClick={() => setMode('register')} type="button">
          Inscription
        </button>
      </div>

      <form onSubmit={submit} className="stack">
        {mode === 'register' ? (
          <label>
            Nom complet
            <input value={form.fullName} onChange={(e) => setForm({ ...form, fullName: e.target.value })} required />
          </label>
        ) : null}

        <label>
          Courriel
          <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
        </label>

        <label>
          Mot de passe
          <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        </label>

        <button type="submit" className="primary" disabled={loading}>
          {loading ? 'Chargement...' : mode === 'login' ? 'Se connecter' : 'Creer mon compte'}
        </button>
      </form>
    </section>
  );
}

