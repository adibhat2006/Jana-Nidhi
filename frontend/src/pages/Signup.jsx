import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router-dom';
import { resolvePostAuthDestination } from '../utils/guestContext';
import PhoneOtpForm from '../components/PhoneOtpForm';
import { useAuth } from '../context/AuthContext';

export default function Signup() {
  const { t, i18n } = useTranslation();
  const { signup, updateProfile } = useAuth();
  const navigate = useNavigate();

  const [authMode, setAuthMode] = useState('email');

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (password.length < 6) {
      setError(t('auth.passwordTooShort'));
      return;
    }
    setSubmitting(true);
    try {
      const newUser = await signup({
        email: email.trim(),
        full_name: fullName.trim(),
        password,
        preferred_lang: i18n.language,
      });
      const dest = await resolvePostAuthDestination(newUser, updateProfile);
      navigate(dest, { replace: true });
    } catch (err) {
      if (err?.status === 409) {
        setError(t('auth.emailExists'));
      } else {
        setError(t('auth.signupError'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="admin-login-page">
      <div className="status-card">
        <h2>{t('auth.signupHeading')}</h2>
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
          <PhoneOtpForm purpose="signup" redirectTo="/" />
        ) : (
          <form onSubmit={handleSubmit} className="admin-form">
            <label className="form-label" htmlFor="signup-name">
              {t('auth.fullNameLabel')}
            </label>
            <input
              id="signup-name"
              type="text"
              className="text-input"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />

            <label className="form-label" htmlFor="signup-email">
              {t('auth.emailLabel')}
            </label>
            <input
              id="signup-email"
              type="email"
              className="text-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <label className="form-label" htmlFor="signup-password">
              {t('auth.passwordLabel')}
            </label>
            <input
              id="signup-password"
              type="password"
              className="text-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={6}
              required
            />

            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}

            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? t('auth.signingUp') : t('auth.signupButton')}
            </button>
          </form>
        )}
        <p className="muted-text" style={{ marginTop: '1rem' }}>
          {t('auth.haveAccount')} <Link to="/login">{t('auth.loginLink')}</Link>
        </p>
      </div>
    </section>
  );
}
