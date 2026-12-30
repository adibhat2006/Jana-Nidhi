import { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useInRouterContext, useNavigate } from 'react-router-dom';

function DrawerNavHandler({ onNavigateDone }) {
  const inRouter = useInRouterContext();
  const navigate = useNavigate();

  return (path, options) => {
    onNavigateDone();
    if (inRouter) {
      navigate(path, options);
    } else {
      window.location.assign(path);
    }
  };
}

export default function ProfileDrawer({ isOpen, onClose, user, onLogout }) {
  const { t } = useTranslation();
  const inRouter = useInRouterContext();
  const go = inRouter
    ? DrawerNavHandler({ onNavigateDone: onClose })
    : (path) => {
        onClose();
        window.location.assign(path);
      };

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen || !user) return null;

  const displayName = user.full_name || user.email || user.phone_number || 'User';
  const contactLine = user.email || user.phone_number || '';
  const initial = displayName.trim().charAt(0).toUpperCase() || 'U';

  const handleChangePersona = () => {
    sessionStorage.removeItem('jn_editing_profile');
    go('/', { state: { allowPersonaSelect: true } });
  };

  const handleLogout = () => {
    onLogout();
    onClose();
    window.location.replace('/');
  };

  return (
    <div
      className="profile-drawer-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      data-testid="profile-drawer-backdrop"
    >
      <aside
        className="profile-drawer"
        role="dialog"
        aria-modal="true"
        aria-label={t('auth.navLabel')}
        data-testid="profile-drawer"
      >
        <div className="profile-drawer-header">
          <div className="profile-drawer-identity">
            <span className="profile-avatar" aria-hidden="true">
              {initial}
            </span>
            <div className="profile-drawer-text">
              <div className="profile-drawer-name" title={displayName}>
                {displayName}
              </div>
              {contactLine && contactLine !== displayName && (
                <div className="profile-drawer-contact" title={contactLine}>
                  {contactLine}
                </div>
              )}
            </div>
          </div>
          <button
            type="button"
            className="guest-banner-close"
            onClick={onClose}
            aria-label={t('authPrompt.cancel')}
            data-testid="profile-drawer-close"
          >
            ×
          </button>
        </div>

        <nav className="profile-drawer-nav" aria-label={t('auth.navLabel')}>
          <button
            type="button"
            className="profile-drawer-item"
            onClick={() => go('/profile')}
            data-testid="nav-my-profile"
          >
            {t('nav.myProfile')}
          </button>
          <button
            type="button"
            className="profile-drawer-item"
            onClick={() => go('/history')}
            data-testid="nav-history"
          >
            {t('nav.history')}
          </button>
          <button
            type="button"
            className="profile-drawer-item"
            onClick={() => go('/reminders')}
            data-testid="nav-my-wishlist"
          >
            {t('auth.myReminders')}
          </button>
          <button
            type="button"
            className="profile-drawer-item"
            onClick={handleChangePersona}
            data-testid="nav-change-persona"
          >
            {t('drawer.checkSomeoneElse')}
          </button>
        </nav>

        <div className="profile-drawer-footer">
          <button
            type="button"
            className="profile-drawer-item profile-drawer-logout"
            onClick={handleLogout}
            data-testid="nav-logout"
          >
            {t('auth.logout')}
          </button>
        </div>
      </aside>
    </div>
  );
}
