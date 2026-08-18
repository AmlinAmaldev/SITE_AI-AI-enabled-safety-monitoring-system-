function StatCard({
  title,
  value,
  description,
  icon,
  type = "normal"
}) {
  return (
    <div className={`stat-card ${type}`}>

      <div className="stat-card-top">

        <div className="stat-icon">
          {icon}
        </div>

        <div className="stat-title">
          {title}
        </div>

      </div>


      <div className="stat-value">
        {value}
      </div>


      <div className="stat-description">
        {description}
      </div>

    </div>
  );
}

export default StatCard;