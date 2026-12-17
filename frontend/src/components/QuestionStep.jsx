import { useTranslation } from 'react-i18next';

/**
 * Income range presets mapped to the upper bound of each bracket.
 * Boundary choice: mapping to the bracket's upper bound is conservative so that
 * `annual_income <= limit` rules only match when the entire selected bracket
 * is within the scheme's income ceiling (and matches exact thresholds like 200k/250k).
 */
const INCOME_RANGES = [
  { label: 'Up to ₹1,00,000', value: 100000 },
  { label: '₹1,00,001 – ₹2,00,000', value: 200000 },
  { label: '₹2,00,001 – ₹2,50,000', value: 250000 },
  { label: '₹2,50,001 – ₹4,00,000', value: 400000 },
  { label: 'Above ₹4,00,000', value: 500000 },
];

export default function QuestionStep({ question, value, onChange }) {
  const { t } = useTranslation();

  const handleNumberChange = (e) => {
    const raw = e.target.value;
    if (raw === '') {
      onChange(undefined);
      return;
    }
    const parsed = Number(raw);
    if (!Number.isNaN(parsed)) {
      onChange(parsed);
    }
  };

  return (
    <div className="question-step">
      <h2 className="question-title">{question.question}</h2>
      {question.help && <p className="question-help">{question.help}</p>}

      {question.data_type === 'boolean' && (
        <div className="chip-group" role="group" aria-label={question.question}>
          <button
            type="button"
            className={`choice-chip ${value === true ? 'selected' : ''}`}
            onClick={() => onChange(true)}
            aria-pressed={value === true}
          >
            {t('common.yes')}
          </button>
          <button
            type="button"
            className={`choice-chip ${value === false ? 'selected' : ''}`}
            onClick={() => onChange(false)}
            aria-pressed={value === false}
          >
            {t('common.no')}
          </button>
        </div>
      )}

      {question.data_type === 'enum' && (
        <div className="chip-group" role="group" aria-label={question.question}>
          {(question.enum_options || []).map((option) => (
            <button
              key={option}
              type="button"
              className={`choice-chip ${value === option ? 'selected' : ''}`}
              onClick={() => onChange(option)}
              aria-pressed={value === option}
            >
              {option.replace(/_/g, ' ')}
            </button>
          ))}
        </div>
      )}

      {question.data_type === 'number' && question.code === 'annual_income' && (
        <div className="income-input-group">
          <div className="chip-group" role="group" aria-label={question.question}>
            {INCOME_RANGES.map((range) => (
              <button
                key={range.value}
                type="button"
                className={`choice-chip ${value === range.value ? 'selected' : ''}`}
                onClick={() => onChange(range.value)}
                aria-pressed={value === range.value}
              >
                {range.label}
              </button>
            ))}
          </div>
          <label className="number-label">
            <span>{t('wizard.customIncomeLabel')}</span>
            <input
              type="number"
              className="number-input"
              min="0"
              value={value ?? ''}
              onChange={handleNumberChange}
              placeholder={t('wizard.numberPlaceholder')}
            />
          </label>
        </div>
      )}

      {question.data_type === 'number' && question.code !== 'annual_income' && (
        <input
          type="number"
          className="number-input"
          aria-label={question.question}
          min="0"
          value={value ?? ''}
          onChange={handleNumberChange}
          placeholder={t('wizard.numberPlaceholder')}
        />
      )}
    </div>
  );
}
