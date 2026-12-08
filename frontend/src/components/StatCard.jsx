export default function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
}) {
  return (
    <div className="stat-card">
      <div className="stat-heading">
        <span>{title}</span>
        {Icon && <Icon size={20} />}
      </div>

      <h2>{value}</h2>

      <p>{subtitle}</p>
    </div>
  );
}