import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router-dom';
import { deleteSearchHistory, getSearchHistory } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function History() {
  const { t } = useTranslation();
  const { user, loading: authLoading, updateProfile } = useAuth();
  const navigate = useNavigate();

  const [state, setState] = useState({ loading: true, items: [], error: false });
  const [settingDefaultId, setSettingDefaultId] = useState(null);

  const loadHistory = useCallback(() => {
    setState({ loading: true, items: [], error: false });
    getSearchHistory()
      .then((items) =>
        setState({ loading: false, items: Array.isArray(items) ? items : [], error: false })
      )
      .catch(() => setState({ loading: false, items: [], error: true }));
  }, []);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      navigate('/login', { replace: true });
      return;
    }
    loadHistory();
  }, [authLoading, user, navigate, loadHistory]);

  const handleViewMatches = (item) => {
    sessionStorage.setItem(
      `jn_wizard_${item.persona_code}`,
      JSON.stringify({ answers: item.profile_answers || {}, step: 0 })
    );
    navigate(`/results/${item.persona_code}`);
  };

  const handleDelete = async (historyId) => {
    try {
      await deleteSearchHistory(historyId);
      setState((prev) => ({
        ...prev,
        items: prev.items.filter((item) => item.id !== historyId),
      }));
    } catch {
      setState((prev) => ({ ...prev, error: true }));
    }
  };

  const handleSetAsDefault = async (item) => {
    setSettingDefaultId(item.id);
    try {
      await updateProfile({
        persona_code: item.persona_code,
        profile_answers: item.profile_answers || {},
      });
    } catch {
      setState((prev) => ({ ...prev, error: true }));
    } finally {
      setSettingDefaultId(null);
    }
  };

  const isDefaultItem = (item) => {
    if (!user || user.persona_code !== item.persona_code) return false;
    const norm = (obj) => {
      const out = {};
      for (const k of Object.keys(obj || {}).sort()) {
        if (obj[k] !== undefined && obj[k] !== null && obj[k] !== '') out[k] = obj[k];
      }
      return JSON.stringify(out);
    };
    return norm(user.profile_answers) === norm(item.profile_answers);
  };

  if (authLoading || state.loading) {
    return (
      <section className="results-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (state.error) {
    return (
      <section className="results-page error-box" role="alert">
        <p>{t('history.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={loadHistory}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  return (
    <section className="results-page">
      <div className="results-header">
        <h2>{t('history.heading')}</h2>
      </div>

      {state.items.length === 0 ? (
        <div className="empty-box">
          <p>{t('history.empty')}</p>
          <Link to="/" className="btn btn-primary">
            {t('history.startSearch')}
          </Link>
        </div>
      ) : (
        <div className="scheme-list">
          {state.items.map((item) => {
            const personaLabel = t(`personas.${item.persona_code}`, {
              defaultValue: item.persona_code,
            });
            const dateTime = item.created_at ? new Date(item.created_at).toLocaleString() : '';
            return (
              <article
                key={item.id}
                className="scheme-card"
                data-testid={`history-card-${item.id}`}
              >
                <div className="scheme-card-header">
                  <h3 className="scheme-title">{personaLabel}</h3>
                  <span className="profile-history-badge">
                    {t('history.eligibleCount', { count: item.match_count })}
                  </span>
                </div>
                <div className="scheme-meta">
                  {item.label && <span>{item.label}</span>}
                  {dateTime && <span>{dateTime}</span>}
                </div>
                <div className="scheme-actions">
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => handleViewMatches(item)}
                    data-testid={`history-view-${item.id}`}
                  >
                    {t('drawer.viewMatches')}
                  </button>
                  {isDefaultItem(item) ? (
                    <span
                      className="status-badge status-ok"
                      data-testid={`history-default-badge-${item.id}`}
                    >
                      {t('results.defaultProfileBadge')}
                    </span>
                  ) : (
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={settingDefaultId === item.id}
                      onClick={() => handleSetAsDefault(item)}
                      data-testid={`history-set-default-${item.id}`}
                    >
                      {t('history.setAsDefault')}
                    </button>
                  )}
                  <button
                    type="button"
                    className="btn btn-ghost"
                    onClick={() => handleDelete(item.id)}
                    data-testid={`delete-history-${item.id}`}
                  >
                    {t('history.delete')}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
