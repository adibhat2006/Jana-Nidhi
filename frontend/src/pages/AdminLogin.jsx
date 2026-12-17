import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { adminLogin } from '../api/client';

export default function AdminLogin() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setErrorMsg('');
    try {
      await adminLogin(email.trim(), password);
      navigate('/admin');
    } catch (err) {
      if (err?.status === 401) {
        setErrorMsg(t('admin.invalidCredentials'));
      } else if (err?.status === 429) {
        setErrorMsg(t('admin.rateLimited'));
      } else {
        setErrorMsg(t('admin.loginError'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="admin-login-page">
      <div className="status-card admin-login-card">
        <h2>{t('admin.loginHeading')}</h2>
        <form className="admin-form" onSubmit={handleSubmit}>
          <label className="form-label">
            <span>{t('admin.email')}</span>
            <input
              type="email"
              className="text-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
          </label>
          <label className="form-label">
            <span>{t('admin.password')}</span>
            <input
              type="password"
              className="text-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />
          </label>
          {errorMsg && (
            <p className="form-error" role="alert">
              {errorMsg}
            </p>
          )}
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? t('admin.signingIn') : t('admin.signIn')}
          </button>
        </form>
      </div>
    </section>
  );
}
