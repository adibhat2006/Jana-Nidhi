import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router-dom';
import { deleteReminder, getMyReminders } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function MyReminders() {
  const { t, i18n } = useTranslation();
  const { user, loading: authLoading } = useAuth();
  const navigate = useNavigate();

  const [state, setState] = useState({ loading: true, items: [], error: false });

  const loadReminders = useCallback(() => {
    setState({ loading: true, items: [], error: false });
    getMyReminders(i18n.language)
      .then((items) => setState({ loading: false, items, error: false }))
      .catch(() => setState({ loading: false, items: [], error: true }));
  }, [i18n.language]);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      navigate('/login', { replace: true, state: { from: '/reminders' } });
      return;
    }
    loadReminders();
  }, [authLoading, user, navigate, loadReminders]);

  const handleUnsubscribe = async (id) => {
    try {
      await deleteReminder(id);
      setState((prev) => ({
        ...prev,
        items: prev.items.filter((item) => item.id !== id),
      }));
    } catch {
      setState((prev) => ({ ...prev, error: true }));
    }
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
        <p>{t('myReminders.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={loadReminders}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  const isSmsUser =
    user?.preferred_channel === 'sms' || (!user?.email && Boolean(user?.phone_number));

  return (
    <section className="results-page">
      <div className="results-header">
        <h2>{t('myReminders.heading')}</h2>
        <p className="muted-text" data-testid="notification-channel-info">
          {isSmsUser
            ? t('myReminders.alertsSms', { phone: user?.phone_number })
            : t('myReminders.alertsEmail', { email: user?.email })}
        </p>
      </div>

      {state.items.length === 0 ? (
        <div className="empty-box">
          <p>{t('myReminders.empty')}</p>
          <Link to="/" className="btn btn-primary">
            {t('myReminders.browseSchemes')}
          </Link>
        </div>
      ) : (
        <div className="scheme-list">
          {state.items.map((item) => (
            <article key={item.id} className="scheme-card">
              <div className="scheme-card-header">
                <h3 className="scheme-title">{item.scheme_name}</h3>
              </div>
              <div className="scheme-meta">
                <span>
                  {item.is_rolling || !item.deadline_date
                    ? t('results.rollingDeadline')
                    : t('results.deadline', { date: item.deadline_date })}
                </span>
                <span>{t('myReminders.remindOn', { date: item.remind_on })}</span>
              </div>
              <div className="scheme-actions">
                <Link className="btn btn-secondary" to={`/schemes/${item.scheme_id}`}>
                  {t('common.viewDetails')}
                </Link>
                <button
                  type="button"
                  className="btn btn-ghost"
                  onClick={() => handleUnsubscribe(item.id)}
                >
                  {t('myReminders.unsubscribe')}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
