import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { getSchemeDetail, postReminder } from '../api/client';
import ApplicationFlowSection from '../components/ApplicationFlowSection';
import AuthPromptModal from '../components/AuthPromptModal';
import Banner from '../components/Banner';
import { useAuth } from '../context/AuthContext';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function SchemeDetail() {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [state, setState] = useState({ loading: true, scheme: null, error: null });
  const [email, setEmail] = useState(() => user?.email || '');
  const [reminderState, setReminderState] = useState({ status: 'idle', message: '' });
  const [showAuthModal, setShowAuthModal] = useState(false);

  useEffect(() => {
    if (user?.email) {
      setEmail((prev) => prev || user.email);
    }
  }, [user]);

  const loadDetail = useCallback(() => {
    setState({ loading: true, scheme: null, error: null });
    getSchemeDetail(id, i18n.language)
      .then((scheme) => {
        setState({ loading: false, scheme, error: null });
      })
      .catch((err) => {
        setState({
          loading: false,
          scheme: null,
          error: err?.status === 404 ? 'not_found' : 'error',
        });
      });
  }, [id, i18n.language]);

  useEffect(() => {
    loadDetail();
  }, [loadDetail]);

  const isSmsUser =
    user?.preferred_channel === 'sms' || (!user?.email && Boolean(user?.phone_number));

  const handleReminderSubmit = async (e) => {
    e.preventDefault();
    if (!user) {
      setShowAuthModal(true);
      return;
    }
    if (isSmsUser) {
      setReminderState({ status: 'submitting', message: '' });
      try {
        await postReminder(id);
        setReminderState({ status: 'success', message: t('reminder.success') });
      } catch (err) {
        if (err?.status === 409) {
          setReminderState({ status: 'error', message: t('reminder.duplicate') });
        } else {
          setReminderState({ status: 'error', message: t('reminder.error') });
        }
      }
      return;
    }
    const trimmed = email.trim();
    if (!EMAIL_RE.test(trimmed)) {
      setReminderState({ status: 'error', message: t('reminder.invalidEmail') });
      return;
    }
    setReminderState({ status: 'submitting', message: '' });
    try {
      await postReminder(id, trimmed);
      setReminderState({ status: 'success', message: t('reminder.success') });
      setEmail('');
    } catch (err) {
      if (err?.status === 409) {
        setReminderState({ status: 'error', message: t('reminder.duplicate') });
      } else {
        setReminderState({ status: 'error', message: t('reminder.error') });
      }
    }
  };

  if (state.loading) {
    return (
      <section className="detail-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (state.error === 'not_found') {
    return (
      <section className="detail-page error-box" role="alert">
        <p>{t('schemeDetail.notFound')}</p>
        <button type="button" className="btn btn-secondary" onClick={() => navigate(-1)}>
          {t('schemeDetail.backToResults')}
        </button>
      </section>
    );
  }

  if (state.error || !state.scheme) {
    return (
      <section className="detail-page error-box" role="alert">
        <p>{t('schemeDetail.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={loadDetail}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  const s = state.scheme;
  const hasFixedDeadline = !s.is_rolling && Boolean(s.deadline_date);
  const hasBenefit = s.annual_benefit_value !== null && s.annual_benefit_value !== undefined;
  const isUnverified = !s.verification_status || s.verification_status === 'unverified';

  return (
    <section className="detail-page">
      <div className="results-banners">
        {s.is_sample && <Banner variant="warning">{t('banners.sampleData')}</Banner>}
        {isUnverified && <Banner variant="warning">{t('results.unverifiedNotice')}</Banner>}
        <Banner variant="info">{t('banners.disclaimer')}</Banner>
      </div>

      <article className="status-card detail-card">
        <div className="scheme-card-header">
          <h2>{s.name}</h2>
          <span className="level-badge">{s.level.toUpperCase()}</span>
        </div>

        <p className="detail-description">{s.description}</p>

        <div className="detail-meta-grid">
          <span>{t('schemeDetail.provider', { provider: s.provider })}</span>
          <span>
            {t('schemeDetail.state', {
              state: s.state_code || t('schemeDetail.allStates'),
            })}
          </span>
          <span>
            {hasBenefit
              ? t('results.annualBenefit', { amount: s.annual_benefit_value.toLocaleString() })
              : t('results.amountVaries')}
          </span>
          <span>
            {s.is_rolling || !s.deadline_date
              ? t('results.rollingDeadline')
              : t('results.deadline', { date: s.deadline_date })}
          </span>
        </div>

        <div className="detail-section">
          <h3>{t('schemeDetail.documentsHeading')}</h3>
          <ul className="detail-list">
            {s.documents.map((doc) => (
              <li key={doc.id}>
                <span>{doc.name}</span>{' '}
                <span className="muted-text">
                  ({doc.is_mandatory ? t('schemeDetail.mandatory') : t('schemeDetail.optional')})
                </span>
              </li>
            ))}
          </ul>
        </div>

        <div className="detail-section">
          <h3>{t('schemeDetail.rulesHeading')}</h3>
          {s.rules.length === 0 ? (
            <p className="muted-text">{t('schemeDetail.noRules')}</p>
          ) : (
            <ul className="detail-list">
              {s.rules.map((rule, idx) => (
                <li key={`${rule.group_no}-${rule.attribute_code}-${idx}`}>{rule.reason}</li>
              ))}
            </ul>
          )}
        </div>

        <ApplicationFlowSection scheme={s} />

        <div className="reminder-box" data-testid="reminder-section">
          <h3>{t('reminder.heading')}</h3>
          {hasFixedDeadline ? (
            <form className="reminder-form" onSubmit={handleReminderSubmit} noValidate>
              <p className="muted-text">
                {isSmsUser ? t('reminder.smsHelperText') : t('reminder.helperText')}
              </p>
              {isSmsUser ? (
                <div className="reminder-input-row">
                  <span className="muted-text">
                    {t('reminder.smsTargetNote', { phone: user?.phone_number })}
                  </span>
                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={reminderState.status === 'submitting'}
                    data-testid="reminder-submit"
                  >
                    {reminderState.status === 'submitting'
                      ? t('reminder.submitting')
                      : t('wishlist.save')}
                  </button>
                </div>
              ) : (
                <>
                  <label htmlFor="reminder-email" className="form-label">
                    {t('reminder.emailLabel')}
                  </label>
                  <div className="reminder-input-row">
                    <input
                      id="reminder-email"
                      type="email"
                      className="text-input"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder={t('reminder.emailPlaceholder')}
                      required
                    />
                    <button
                      type="submit"
                      className="btn btn-primary"
                      disabled={reminderState.status === 'submitting'}
                      data-testid="reminder-submit"
                    >
                      {reminderState.status === 'submitting'
                        ? t('reminder.submitting')
                        : t('reminder.submit')}
                    </button>
                  </div>
                </>
              )}
              {reminderState.message && (
                <p
                  className={reminderState.status === 'success' ? 'form-success' : 'form-error'}
                  role="status"
                >
                  {reminderState.message}
                </p>
              )}
              {!user && (
                <p className="muted-text" style={{ marginTop: '0.5rem' }}>
                  <Link to="/login">{t('auth.loginLink')}</Link> /{' '}
                  <Link to="/signup">{t('auth.signupLink')}</Link> — {t('reminder.loginPrompt')}
                </p>
              )}
            </form>
          ) : (
            <p className="muted-text" data-testid="reminder-rolling-note">
              {t('reminder.rollingNote')}
            </p>
          )}
        </div>

        <div className="detail-links">
          <a
            href={s.apply_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-primary"
          >
            {t('schemeDetail.applyLink')}
          </a>
          {s.source_url && (
            <a
              href={s.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-secondary"
            >
              {t('schemeDetail.sourceLink')}
            </a>
          )}
          <button type="button" className="btn btn-ghost" onClick={() => navigate(-1)}>
            {t('schemeDetail.backToResults')}
          </button>
        </div>

        {s.last_verified_on && (
          <p className="muted-text detail-verified">
            {t('schemeDetail.lastVerified', { date: s.last_verified_on })}
          </p>
        )}
      </article>

      <AuthPromptModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        pendingSchemeId={Number(id)}
      />
    </section>
  );
}
