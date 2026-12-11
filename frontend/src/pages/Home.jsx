import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { getHealth } from '../api/client';

export default function Home() {
  const { t } = useTranslation();
  const [state, setState] = useState({ loading: true, data: null, error: false });

  useEffect(() => {
    let active = true;
    getHealth()
      .then((data) => {
        if (active) {
          setState({ loading: false, data, error: false });
        }
      })
      .catch(() => {
        if (active) {
          setState({ loading: false, data: null, error: true });
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const isHealthy = !state.loading && !state.error && state.data?.status === 'ok' && state.data?.db;

  return (
    <section className="status-card" aria-live="polite">
      <h2>{t('home.heading')}</h2>
      <p>{t('app.subtitle')}</p>
      <p>{t('home.description')}</p>

      {state.loading && <span className="status-badge status-loading">{t('home.checking')}</span>}

      {!state.loading && isHealthy && (
        <div>
          <span className="status-badge status-ok">{t('home.backendOk')}</span>
          <p>{t('home.databaseConnected')}</p>
        </div>
      )}

      {!state.loading && !isHealthy && (
        <div>
          <span className="status-badge status-error">{t('home.backendError')}</span>
          <p>{t('home.databaseDisconnected')}</p>
        </div>
      )}
    </section>
  );
}
