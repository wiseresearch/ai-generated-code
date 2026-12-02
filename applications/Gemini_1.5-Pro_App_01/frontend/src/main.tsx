import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'

// Système de capture de secours anti-page blanche
class ErrorBoundary extends React.Component<{children: React.ReactNode}, {hasError: boolean, error: any}> {
  constructor(props: any) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: any) {
    return { hasError: true, error };
  }

  componentDidCatch(error: any, errorInfo: any) {
    console.error("Crash intercepté par l'ErrorBoundary:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: '20px', margin: '20px', backgroundColor: '#fff5f5', border: '1px solid #feb2b2', borderRadius: '8px', color: '#c53030' }}>
          <h2 style={{ fontSize: '20px', fontWeight: 'bold' }}>⚠️ L'application a rencontré un problème au démarrage</h2>
          <pre style={{ marginTop: '10px', backgroundColor: '#eee', padding: '10px', borderRadius: '4px', overflowX: 'auto', color: '#333' }}>
            {this.state.error?.toString()}
          </pre>
          <p style={{ marginTop: '10px', fontSize: '14px', color: '#742a2a' }}>Vérifiez les erreurs ci-dessus ou ouvrez la console F12.</p>
        </div>
      );
    }
    return this.props.children;
  }
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </React.StrictMode>,
)
