const PERSONA_ICONS = {
  student: '🎓',
  employee: '💼',
  senior_citizen: '👴',
  farmer_entrepreneur: '🌾',
  general: '👥',
};

export default function PersonaCard({ persona, onSelect }) {
  const icon = PERSONA_ICONS[persona.code] || '📋';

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
      <span className="persona-labels">
        <span className="persona-name-primary">{persona.name_en}</span>
        <span className="persona-name-secondary">{persona.name_kn}</span>
      </span>
    </button>
  );
}
