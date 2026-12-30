import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { getPersonas } from '../api/client';
import GuestAlertBanner from '../components/GuestAlertBanner';
import PersonaCard from '../components/PersonaCard';
import { useAuth } from '../context/AuthContext';

export default function Landing() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const { user, loading: authLoading } = useAuth();
  const [state, setState] = useState({ loading: true, personas: [], error: false });

  useEffect(() => {
    if (
      !authLoading &&
      !location.state?.editingProfile &&
      !location.state?.allowPersonaSelect &&
      user?.persona_code &&
      user?.profile_answers
    ) {
      sessionStorage.setItem(
        `jn_wizard_${user.persona_code}`,
        JSON.stringify({ answers: user.profile_answers, step: 0 })
      );
      navigate(`/results/${user.persona_code}`, { replace: true });
    }
  }, [authLoading, location.state, user, navigate]);

  const loadPersonas = useCallback(() => {
    setState({ loading: true, personas: [], error: false });
    getPersonas(i18n.language)
      .then((data) => {
        setState({ loading: false, personas: data, error: false });
      })
      .catch(() => {
        setState({ loading: false, personas: [], error: true });
      });
  }, [i18n.language]);

  useEffect(() => {
    loadPersonas();
  }, [loadPersonas]);

  const handleSelectPersona = (code) => {
    navigate(`/wizard/${code}`);
  };

  return (
    <section className="landing-page">
      <GuestAlertBanner />
      <div className="page-intro">
        <h2>{t('landing.heading')}</h2>
        <p>{t('landing.subheading')}</p>
      </div>

      {state.loading && (
        <div className="persona-grid" aria-busy="true" aria-label={t('common.loading')}>
          {[1, 2, 3, 4, 5].map((n) => (
            <div key={n} className="persona-skeleton" />
          ))}
        </div>
      )}

      {!state.loading && state.error && (
        <div className="error-box" role="alert">
          <p>{t('landing.loadError')}</p>
          <button type="button" className="btn btn-primary" onClick={loadPersonas}>
            {t('common.retry')}
          </button>
        </div>
      )}

      {!state.loading && !state.error && state.personas.length === 0 && (
        <p className="empty-box">{t('landing.empty')}</p>
      )}

      {!state.loading && !state.error && state.personas.length > 0 && (
        <div className="persona-grid">
          {state.personas.map((persona) => (
            <PersonaCard key={persona.code} persona={persona} onSelect={handleSelectPersona} />
          ))}
        </div>
      )}

      <div className="landing-footer">
        <Link to="/health-status" className="text-link">
          {t('landing.healthLink')}
        </Link>
      </div>
    </section>
  );
}
