import { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { savePendingGuestContext } from '../utils/guestContext';

export default function AuthPromptModal({
  isOpen,
  onClose,
  personaCode = null,
  profileAnswers = null,
  pendingSchemeId = null,
}) {
  const { t } = useTranslation();
  const navigate = useNavigate();

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const handleNavigate = (path) => {
    savePendingGuestContext({ personaCode, profileAnswers, pendingSchemeId });
    onClose();
    navigate(path);
  };

  return (
    <div
      className="auth-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      data-testid="auth-prompt-modal"
    >
      <div
        className="auth-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-prompt-title"
      >
        <h3 id="auth-prompt-title">{t('authPrompt.title')}</h3>
        <p className="muted-text">{t('authPrompt.message')}</p>
        <div className="auth-modal-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => handleNavigate('/login')}
            data-testid="auth-prompt-login"
          >
            {t('authPrompt.login')}
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => handleNavigate('/signup')}
            data-testid="auth-prompt-signup"
          >
            {t('authPrompt.signup')}
          </button>
          <button
            type="button"
            className="btn btn-ghost"
            onClick={onClose}
            data-testid="auth-prompt-close"
          >
            {t('authPrompt.cancel')}
          </button>
        </div>
      </div>
    </div>
  );
}
