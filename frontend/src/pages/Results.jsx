import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { postMatch } from '../api/client';
import Banner from '../components/Banner';
import QuestionStep from '../components/QuestionStep';
import SchemeCard from '../components/SchemeCard';
import StatusBadge from '../components/StatusBadge';

function loadWizardState(code) {
  try {
    const raw = sessionStorage.getItem(`jn_wizard_${code}`);
    if (!raw) return { answers: {}, step: 0 };
    const parsed = JSON.parse(raw);
    return {
      answers: parsed?.answers && typeof parsed.answers === 'object' ? parsed.answers : {},
      step: typeof parsed?.step === 'number' ? parsed.step : 0,
    };
  } catch {
    return { answers: {}, step: 0 };
  }
}

const LEVELS = ['all', 'central', 'state', 'private', 'csr'];

export default function Results() {
  const { code } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [state, setState] = useState({ loading: true, data: null, error: false });
  const [levelFilter, setLevelFilter] = useState('all');
  const [assistantValue, setAssistantValue] = useState(undefined);

  const runMatch = useCallback(
    (overrideAnswers) => {
      setState({ loading: true, data: null, error: false });
      const answers = overrideAnswers ?? loadWizardState(code).answers;
      postMatch({ persona: code, lang: i18n.language, answers })
        .then((data) => {
          setAssistantValue(undefined);
          setState({ loading: false, data, error: false });
        })
        .catch(() => {
          setState({ loading: false, data: null, error: true });
        });
    },
    [code, i18n.language]
  );

  useEffect(() => {
    runMatch();
  }, [runMatch]);

  const handleAssistantApply = () => {
    const nextQ = state.data?.next_question;
    if (!nextQ || assistantValue === undefined) return;
    const saved = loadWizardState(code);
    const updatedAnswers = { ...saved.answers, [nextQ.code]: assistantValue };
    sessionStorage.setItem(
      `jn_wizard_${code}`,
      JSON.stringify({ answers: updatedAnswers, step: saved.step })
    );
    runMatch(updatedAnswers);
  };

  const handleStartOver = () => {
    sessionStorage.removeItem(`jn_wizard_${code}`);
    navigate('/');
  };

  if (state.loading) {
    return (
      <section className="results-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (state.error || !state.data) {
    return (
      <section className="results-page error-box" role="alert">
        <p>{t('results.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={() => runMatch()}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  const {
    eligible = [],
    need_info: needInfo = [],
    next_question: nextQuestion = null,
    not_eligible_count: notEligibleCount = 0,
  } = state.data;

  const hasSample = eligible.some((s) => s.is_sample);
  const filteredEligible =
    levelFilter === 'all' ? eligible : eligible.filter((s) => s.level === levelFilter);

  const filterLabels = {
    all: t('results.filterAll'),
    central: t('results.filterCentral'),
    state: t('results.filterState'),
    private: t('results.filterPrivate'),
    csr: t('results.filterCsr'),
  };

  return (
    <section className="results-page">
      <div className="results-banners">
        {hasSample && <Banner variant="warning">{t('banners.sampleData')}</Banner>}
        <Banner variant="info">{t('banners.disclaimer')}</Banner>
      </div>

      <div className="results-header">
        <h2>{t('results.heading')}</h2>
        <p className="results-count">{t('results.eligibleCount', { count: eligible.length })}</p>
      </div>

      {eligible.length > 0 && (
        <div className="chip-group" role="group" aria-label={t('results.heading')}>
          {LEVELS.map((lvl) => {
            const count =
              lvl === 'all' ? eligible.length : eligible.filter((s) => s.level === lvl).length;
            return (
              <button
                key={lvl}
                type="button"
                className={`choice-chip ${levelFilter === lvl ? 'selected' : ''}`}
                onClick={() => setLevelFilter(lvl)}
                aria-pressed={levelFilter === lvl}
              >
                {filterLabels[lvl]} ({count})
              </button>
            );
          })}
        </div>
      )}

      {filteredEligible.length === 0 ? (
        <p className="empty-box">{t('results.noEligible')}</p>
      ) : (
        <div className="scheme-list">
          {filteredEligible.map((scheme) => (
            <SchemeCard key={scheme.id} scheme={scheme} />
          ))}
        </div>
      )}

      {nextQuestion && (
        <section className="assistant-card" data-testid="eligibility-assistant">
          <h3>{t('results.assistantHeading')}</h3>
          <p className="muted-text">{t('results.assistantHint')}</p>
          <QuestionStep
            question={nextQuestion}
            value={assistantValue}
            onChange={setAssistantValue}
          />
          <button
            type="button"
            className="btn btn-primary"
            disabled={assistantValue === undefined}
            onClick={handleAssistantApply}
            data-testid="assistant-apply"
          >
            {t('results.assistantApply')}
          </button>
        </section>
      )}

      {needInfo.length > 0 && (
        <details className="need-info-section" open>
          <summary className="need-info-summary">
            {t('results.needInfoHeading', { count: needInfo.length })}
          </summary>
          <p className="need-info-hint">{t('results.needInfoHint')}</p>
          <div className="need-info-list">
            {needInfo.map((item) => (
              <article key={item.id} className="need-info-card">
                <div className="scheme-card-header">
                  <h4>{item.name}</h4>
                  <StatusBadge variant="info" label={t('results.needInfoBadge')} />
                </div>
                <p className="missing-fields">
                  {t('results.missingLabel', { fields: item.missing.join(', ') })}
                </p>
              </article>
            ))}
          </div>
          <Link className="btn btn-secondary" to={`/wizard/${code}`}>
            {t('results.answerMore')}
          </Link>
        </details>
      )}

      <div className="results-footer">
        {notEligibleCount > 0 && (
          <p className="muted-text">{t('results.notEligibleCount', { count: notEligibleCount })}</p>
        )}
        <button type="button" className="btn btn-secondary" onClick={handleStartOver}>
          {t('common.startOver')}
        </button>
      </div>
    </section>
  );
}
