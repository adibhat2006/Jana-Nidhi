import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const { t } = useTranslation();
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from || '/';

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login({ email: email.trim(), password });
      navigate(redirectTo, { replace: true });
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
        <p className="muted-text" style={{ marginTop: '1rem' }}>
          {t('auth.noAccount')} <Link to="/signup">{t('auth.signupLink')}</Link>
        </p>
      </div>
    </section>
  );
}
