export default function StatusBadge({ variant, label }) {
  return <span className={`status-badge status-${variant}`}>{label}</span>;
}
