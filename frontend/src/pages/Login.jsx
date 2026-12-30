import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router-dom';
import { resolvePostAuthDestination } from '../utils/guestContext';
import PhoneOtpForm from '../components/PhoneOtpForm';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const { t } = useTranslation();
  const { login, updateProfile } = useAuth();
  const navigate = useNavigate();

  const [authMode, setAuthMode] = useState('email');

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const loggedInUser = await login({ email: email.trim(), password });
      const dest = await resolvePostAuthDestination(loggedInUser, updateProfile);
      navigate(dest, { replace: true });
    } catch (err) {
      if (err?.status === 401) {
        setError(t('auth.invalidCredentials'));
      } else {
        setError(t('auth.loginError'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="admin-login-page">
      <div className="status-card">
        <h2>{t('auth.loginHeading')}</h2>
        <div className="chip-group" role="tablist" style={{ marginBottom: '1rem' }}>
          <button
            type="button"
            role="tab"
            aria-selected={authMode === 'email'}
            className={`choice-chip ${authMode === 'email' ? 'selected' : ''}`}
            onClick={() => setAuthMode('email')}
          >
            {t('auth.useEmail')}
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={authMode === 'phone'}
            className={`choice-chip ${authMode === 'phone' ? 'selected' : ''}`}
            onClick={() => setAuthMode('phone')}
          >
            {t('auth.usePhone')}
          </button>
        </div>

        {authMode === 'phone' ? (
          <PhoneOtpForm purpose="login" />
        ) : (
          <form onSubmit={handleSubmit} className="admin-form">
            <label className="form-label" htmlFor="login-email">
              {t('auth.emailLabel')}
            </label>
            <input
              id="login-email"
              type="email"
              className="text-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <label className="form-label" htmlFor="login-password">
              {t('auth.passwordLabel')}
            </label>
            <input
              id="login-password"
              type="password"
              className="text-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />

            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}

            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? t('auth.loggingIn') : t('auth.loginButton')}
            </button>
          </form>
        )}
        <p className="muted-text" style={{ marginTop: '1rem' }}>
          {t('auth.noAccount')} <Link to="/signup">{t('auth.signupLink')}</Link>
        </p>
      </div>
    </section>
  );
}
