import { useTranslation } from 'react-i18next';

const PERSONA_ICONS = {
  student: '🎓',
  employee: '💼',
  senior_citizen: '👴',
  farmer_entrepreneur: '🌾',
  general: '👥',
};

export default function PersonaCard({ persona, onSelect }) {
  const { t } = useTranslation();
  const icon = PERSONA_ICONS[persona.code] || '📋';
  const label = t(`personas.${persona.code}`, {
    defaultValue: persona.name || persona.name_en,
  });

  return (
    <button
      type="button"
      className="persona-card"
      onClick={() => onSelect(persona.code)}
      data-testid={`persona-card-${persona.code}`}
    >
      <span className="persona-icon" aria-hidden="true">
        {icon}
      </span>
      <span className="persona-name-primary">{label}</span>
    </button>
  );
}
