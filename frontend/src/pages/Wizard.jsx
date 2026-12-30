import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate, useParams } from 'react-router-dom';
import { getQuestions } from '../api/client';
import QuestionStep from '../components/QuestionStep';

function storageKey(code) {
  return `jn_wizard_${code}`;
}

function loadSavedState(code) {
  try {
    const raw = sessionStorage.getItem(storageKey(code));
    if (!raw) {
      return { answers: {}, step: 0 };
    }
    const parsed = JSON.parse(raw);
    return {
      answers: parsed?.answers && typeof parsed.answers === 'object' ? parsed.answers : {},
      step: typeof parsed?.step === 'number' && parsed.step >= 0 ? parsed.step : 0,
    };
  } catch {
    return { answers: {}, step: 0 };
  }
}

export default function Wizard() {
  const { code } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();

  const [trackedCode, setTrackedCode] = useState(code);
  const [questionsState, setQuestionsState] = useState({
    loading: true,
    questions: [],
    error: false,
  });
  const [answers, setAnswers] = useState(() => loadSavedState(code).answers);
  const [step, setStep] = useState(() => loadSavedState(code).step);

  if (trackedCode !== code) {
    const nextSaved = loadSavedState(code);
    setTrackedCode(code);
    setAnswers(nextSaved.answers);
    setStep(nextSaved.step);
  }

  const fetchQuestions = useCallback(() => {
    setQuestionsState({ loading: true, questions: [], error: false });
    getQuestions(code, i18n.language)
      .then((data) => {
        setQuestionsState({ loading: false, questions: data, error: false });
        setStep((prev) => (data.length > 0 ? Math.min(prev, data.length - 1) : 0));
      })
      .catch(() => {
        setQuestionsState({ loading: false, questions: [], error: true });
      });
  }, [code, i18n.language]);

  useEffect(() => {
    fetchQuestions();
  }, [fetchQuestions]);

  useEffect(() => {
    sessionStorage.setItem(storageKey(code), JSON.stringify({ answers, step }));
  }, [code, answers, step]);

  const questions = questionsState.questions;
  const currentQuestion = questions[step];
  const total = questions.length;

  const handleAnswerChange = (newValue) => {
    if (!currentQuestion) return;
    const fieldCode = currentQuestion.field || currentQuestion.code;
    if (newValue === undefined) {
      setAnswers((prev) => {
        const next = { ...prev };
        delete next[fieldCode];
        return next;
      });
      return;
    }
    setAnswers((prev) => ({
      ...prev,
      [fieldCode]: newValue,
    }));
  };

  const advanceOrSubmit = (nextAnswers) => {
    if (step + 1 < total) {
      setStep(step + 1);
    } else {
      sessionStorage.setItem(storageKey(code), JSON.stringify({ answers: nextAnswers, step }));
      sessionStorage.removeItem('jn_editing_profile');
      navigate(`/results/${code}`);
    }
  };

  const handlePreferNotToSay = () => {
    if (!currentQuestion) return;
    const fieldCode = currentQuestion.field || currentQuestion.code;
    const nextAnswers = { ...answers };
    delete nextAnswers[fieldCode];
    setAnswers(nextAnswers);
    advanceOrSubmit(nextAnswers);
  };

  const handleBack = () => {
    if (step > 0) {
      setStep(step - 1);
    } else {
      navigate('/');
    }
  };

  if (questionsState.loading) {
    return (
      <section className="wizard-card" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (questionsState.error) {
    return (
      <section className="wizard-card error-box" role="alert">
        <p>{t('wizard.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={fetchQuestions}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  if (total === 0 || !currentQuestion) {
    return (
      <section className="wizard-card">
        <p>{t('wizard.empty')}</p>
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/')}>
          {t('common.back')}
        </button>
      </section>
    );
  }

  const progressPercent = Math.round(((step + 1) / total) * 100);

  return (
    <section className="wizard-card">
      <div className="wizard-progress">
        <span className="progress-text">{t('wizard.progress', { current: step + 1, total })}</span>
        <div
          className="progress-bar"
          role="progressbar"
          aria-valuenow={step + 1}
          aria-valuemin={1}
          aria-valuemax={total}
        >
          <div className="progress-fill" style={{ width: `${progressPercent}%` }} />
        </div>
      </div>

      <QuestionStep
        question={currentQuestion}
        value={answers[currentQuestion.field || currentQuestion.code]}
        onChange={handleAnswerChange}
      />

      <div className="wizard-actions">
        <button type="button" className="btn btn-secondary" onClick={handleBack}>
          {t('common.back')}
        </button>

        <button
          type="button"
          className="btn btn-ghost"
          onClick={handlePreferNotToSay}
          data-testid="prefer-not-to-say"
        >
          {t('wizard.preferNotToSay')}
        </button>

        <button
          type="button"
          className="btn btn-primary"
          onClick={() => advanceOrSubmit(answers)}
          data-testid="wizard-next"
        >
          {step + 1 < total ? t('common.next') : t('wizard.submit')}
        </button>
      </div>
    </section>
  );
}
