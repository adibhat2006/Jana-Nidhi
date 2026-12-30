import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { resolvePostAuthDestination } from '../utils/guestContext';
import { useAuth } from '../context/AuthContext';

export default function PhoneOtpForm({ purpose = 'login' }) {
  const { t, i18n } = useTranslation();
  const { requestOtp, verifyOtp, updateProfile } = useAuth();
  const navigate = useNavigate();

  const [phone, setPhone] = useState('');
  const [fullName, setFullName] = useState('');
  const [otpCode, setOtpCode] = useState('');
  const [step, setStep] = useState('phone');
  const [normalizedPhone, setNormalizedPhone] = useState('');
  const [cooldown, setCooldown] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = setTimeout(() => setCooldown((prev) => Math.max(0, prev - 1)), 1000);
    return () => clearTimeout(timer);
  }, [cooldown]);

  const handleSendOtp = async (e) => {
    if (e) e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const res = await requestOtp({ phone_number: phone.trim(), purpose });
      setNormalizedPhone(res.phone_number || phone.trim());
      setStep('otp');
      setCooldown(30);
    } catch (err) {
      if (err?.status === 422) {
        setError(t('auth.invalidPhone'));
      } else if (err?.status === 429) {
        setError(t('auth.otpCooldown'));
      } else {
        setError(t('auth.loginError'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleVerifyOtp = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const verifiedUser = await verifyOtp({
        phone_number: normalizedPhone || phone.trim(),
        otp_code: otpCode.trim(),
        full_name: fullName.trim() || undefined,
        preferred_lang: i18n.language,
      });
      const dest = await resolvePostAuthDestination(verifiedUser, updateProfile);
      navigate(dest, { replace: true });
    } catch (err) {
      if (err?.status === 401 || err?.status === 429) {
        setError(t('auth.invalidOtp'));
      } else {
        setError(t('auth.loginError'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (step === 'otp') {
    return (
      <form onSubmit={handleVerifyOtp} className="admin-form">
        <p className="muted-text">{t('auth.otpSentTo', { phone: normalizedPhone })}</p>

        <label className="form-label" htmlFor="otp-code-input">
          {t('auth.otpLabel')}
        </label>
        <input
          id="otp-code-input"
          type="text"
          inputMode="numeric"
          maxLength={6}
          className="text-input"
          value={otpCode}
          onChange={(e) => setOtpCode(e.target.value)}
          placeholder={t('auth.otpPlaceholder')}
          required
        />

        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? t('auth.verifyingOtp') : t('auth.verifyAndContinue')}
        </button>

        <button
          type="button"
          className="btn btn-ghost"
          disabled={cooldown > 0 || submitting}
          onClick={() => handleSendOtp()}
          data-testid="resend-otp-btn"
        >
          {cooldown > 0 ? t('auth.resendIn', { seconds: cooldown }) : t('auth.resendOtp')}
        </button>
      </form>
    );
  }

  return (
    <form onSubmit={handleSendOtp} className="admin-form">
      {purpose === 'signup' && (
        <>
          <label className="form-label" htmlFor="phone-full-name">
            {t('auth.fullNameLabel')}
          </label>
          <input
            id="phone-full-name"
            type="text"
            className="text-input"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
          />
        </>
      )}

      <label className="form-label" htmlFor="phone-number-input">
        {t('auth.phoneLabel')}
      </label>
      <input
        id="phone-number-input"
        type="tel"
        inputMode="numeric"
        className="text-input"
        value={phone}
        onChange={(e) => setPhone(e.target.value)}
        placeholder={t('auth.phonePlaceholder')}
        required
      />

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      <button type="submit" className="btn btn-primary" disabled={submitting}>
        {submitting ? t('auth.sendingOtp') : t('auth.sendOtp')}
      </button>
    </form>
  );
}
