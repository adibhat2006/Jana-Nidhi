import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { getPersonas, getSearchHistory } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function Profile() {
  const { t, i18n } = useTranslation();
  const { user, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const [state, setState] = useState({ loading: true, personas: [], history: [], error: false });

  useEffect(() => {
    if (!authLoading && !user) {
      navigate('/login', { replace: true });
    }
  }, [authLoading, user, navigate]);

  useEffect(() => {
    if (authLoading || !user) return;
    let active = true;
    Promise.all([getPersonas(i18n.language), getSearchHistory()])
      .then(([personas, history]) => {
        if (!active) return;
        setState({
          loading: false,
          personas: Array.isArray(personas) ? personas : [],
          history: Array.isArray(history) ? history : [],
          error: false,
        });
      })
      .catch(() => {
        if (!active) return;
        setState({ loading: false, personas: [], history: [], error: true });
      });
    return () => {
      active = false;
    };
  }, [authLoading, user, i18n.language]);

  if (authLoading) {
    return (
      <section className="results-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (!user) return null;

  const isSms = user.preferred_channel === 'sms' || (!user.email && Boolean(user.phone_number));
  const channelLabel = isSms ? t('profile.channelSms') : t('profile.channelEmail');

  // Keep only the most recent search per persona_code (GET /history is newest first)
  const latestByPersona = {};
  for (const entry of state.history) {
    if (!latestByPersona[entry.persona_code]) {
      latestByPersona[entry.persona_code] = entry;
    }
  }

  const handleViewMatches = (entry) => {
    sessionStorage.setItem(
      `jn_wizard_${entry.persona_code}`,
      JSON.stringify({ answers: entry.profile_answers || {}, step: 0 })
    );
    navigate(`/results/${entry.persona_code}`);
  };

  return (
    <section className="results-page">
      <div className="results-header">
        <h2>{t('profile.heading')}</h2>
      </div>

      <article className="status-card" data-testid="profile-account-card">
        <h3>{t('profile.accountHeading')}</h3>
        <div className="detail-meta-grid">
          <span>
            <strong>{t('auth.fullNameLabel')}:</strong> {user.full_name}
          </span>
          {user.email && (
            <span>
              <strong>{t('auth.emailLabel')}:</strong> {user.email}
            </span>
          )}
          {user.phone_number && (
            <span>
              <strong>{t('auth.phoneLabel')}:</strong> {user.phone_number}
            </span>
          )}
          <span>
            <strong>{t('profile.alertChannelLabel')}:</strong> {channelLabel}
          </span>
        </div>
      </article>

      <section className="detail-section" data-testid="profile-persona-grid">
        <h3>{t('profile.matchesByPersona')}</h3>
        {state.loading ? (
          <p>{t('common.loading')}</p>
        ) : state.error ? (
          <p className="form-error" role="alert">
            {t('history.loadError')}
          </p>
        ) : (
          <div className="persona-grid">
            {state.personas.map((persona) => {
              const latest = latestByPersona[persona.code];
              const personaLabel = t(`personas.${persona.code}`, { defaultValue: persona.name });
              const dateLabel = latest?.created_at
                ? new Date(latest.created_at).toLocaleDateString()
                : '';

              return (
                <article
                  key={persona.code}
                  className="scheme-card"
                  data-testid={`profile-persona-card-${persona.code}`}
                >
                  <div className="scheme-card-header">
                    <h4 className="scheme-title">{personaLabel}</h4>
                    {latest && (
                      <span className="profile-history-badge">
                        {t('profile.matchesCount', { count: latest.match_count })}
                      </span>
                    )}
                  </div>

                  {latest ? (
                    <>
                      <div className="scheme-meta">
                        {latest.label && <span>{latest.label}</span>}
                        {dateLabel && <span>{dateLabel}</span>}
                      </div>
                      <div className="scheme-actions">
                        <button
                          type="button"
                          className="btn btn-primary"
                          onClick={() => handleViewMatches(latest)}
                          data-testid={`profile-persona-view-${persona.code}`}
                        >
                          {t('profile.viewMatches')}
                        </button>
                      </div>
                    </>
                  ) : (
                    <>
                      <p className="muted-text">{t('profile.notSearchedYet')}</p>
                      <div className="scheme-actions">
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => navigate(`/wizard/${persona.code}`)}
                          data-testid={`profile-persona-search-${persona.code}`}
                        >
                          {t('profile.searchNow')}
                        </button>
                      </div>
                    </>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </section>
    </section>
  );
}
