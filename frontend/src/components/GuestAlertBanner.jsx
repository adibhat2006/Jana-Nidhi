import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const DISMISS_KEY = 'dismissedAlertBanner';

export default function GuestAlertBanner() {
  const { t } = useTranslation();
  const { user, loading } = useAuth();
  const [dismissed, setDismissed] = useState(() => {
    try {
      return sessionStorage.getItem(DISMISS_KEY) === 'true';
    } catch {
      return false;
    }
  });

  if (loading || user || dismissed) {
    return null;
  }

  const handleDismiss = () => {
    try {
      sessionStorage.setItem(DISMISS_KEY, 'true');
    } catch {
      // Ignore storage errors
    }
    setDismissed(true);
  };

  return (
    <div
      className="guest-alert-banner"
      role="region"
      aria-label={t('guestBanner.ariaLabel')}
      data-testid="guest-alert-banner"
    >
      <p className="guest-banner-text">{t('guestBanner.text')}</p>
      <div className="guest-banner-actions">
        <Link to="/signup" className="btn btn-primary guest-banner-cta">
          {t('guestBanner.signUp')}
        </Link>
        <button
          type="button"
          className="guest-banner-close"
          onClick={handleDismiss}
          aria-label={t('guestBanner.dismiss')}
          data-testid="guest-banner-close"
        >
          ×
        </button>
      </div>
    </div>
  );
}
