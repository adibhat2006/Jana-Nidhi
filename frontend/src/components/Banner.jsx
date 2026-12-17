export default function Banner({ variant = 'info', children }) {
  return (
    <div className={`banner banner-${variant}`} role={variant === 'warning' ? 'status' : 'note'}>
      <span className="banner-icon" aria-hidden="true">
        {variant === 'warning' ? '⚠' : 'ℹ'}
      </span>
      <span>{children}</span>
    </div>
  );
}
