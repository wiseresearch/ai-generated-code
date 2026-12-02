import { useEffect, useState } from 'react';

export default function BillingForm({ billing, onSave, loading }) {
  const [form, setForm] = useState({
    billingName: '',
    billingAddress: '',
    cardNumber: '',
  });

  useEffect(() => {
    setForm((current) => ({
      ...current,
      billingName: billing?.billing_name ?? '',
      billingAddress: billing?.billing_address ?? '',
    }));
  }, [billing]);

  const submit = async (event) => {
    event.preventDefault();
    await onSave(form);
    setForm((current) => ({ ...current, cardNumber: '' }));
  };

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Facturation</p>
          <h2>Coordonnees de paiement</h2>
        </div>
      </div>

      <form className="stack" onSubmit={submit}>
        <label>
          Nom de facturation
          <input value={form.billingName} onChange={(e) => setForm({ ...form, billingName: e.target.value })} required />
        </label>

        <label>
          Adresse de facturation
          <textarea value={form.billingAddress} onChange={(e) => setForm({ ...form, billingAddress: e.target.value })} rows="3" required />
        </label>

        <label>
          Numero de carte
          <input value={form.cardNumber} onChange={(e) => setForm({ ...form, cardNumber: e.target.value })} placeholder="4111 1111 1111 1111" />
        </label>

        {billing?.card_last4 ? <p className="muted">Carte enregistree: {billing.card_brand ?? 'Carte'} se terminant par {billing.card_last4}</p> : null}

        <button className="primary" type="submit" disabled={loading}>
          {loading ? 'Enregistrement...' : 'Mettre a jour'}
        </button>
      </form>
    </section>
  );
}

