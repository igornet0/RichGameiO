import React from 'react';

interface StatsCardProps {
  icon: React.ReactNode;
  title: string;
  value: string;
  subtitle: string;
  color: 'gold' | 'green' | 'blue' | 'purple' | 'red';
  trend?: {
    direction: 'up' | 'down';
    value: string;
  };
}

const StatsCard: React.FC<StatsCardProps> = ({ 
  icon, 
  title, 
  value, 
  subtitle, 
  color, 
  trend 
}) => {
  return (
    <div className={`stats-card stats-${color}`}>
      <div className="stats-header">
        <div className={`stats-icon icon-${color}`}>
          {icon}
        </div>
        <div className="stats-info">
          <h3 className="stats-title">{title}</h3>
          {trend && (
            <div className={`stats-trend trend-${trend.direction}`}>
              <span className="trend-arrow">
                {trend.direction === 'up' ? '↗' : '↘'}
              </span>
              <span className="trend-value">{trend.value}</span>
            </div>
          )}
        </div>
      </div>
      
      <div className="stats-content">
        <div className="stats-value">{value}</div>
        <div className="stats-subtitle">{subtitle}</div>
      </div>
      
      <div className={`stats-background bg-${color}`}></div>
    </div>
  );
};

export default StatsCard;
