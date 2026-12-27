import React from 'react';
import { AlertTriangle, Info, AlertCircle, Zap, Clock } from 'lucide-react';
import { WorldEvent } from '../store/gameStore';

interface WorldEventCardProps {
  event: WorldEvent;
}

const WorldEventCard: React.FC<WorldEventCardProps> = ({ event }) => {
  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'low':
        return <Info size={20} />;
      case 'medium':
        return <AlertCircle size={20} />;
      case 'high':
        return <AlertTriangle size={20} />;
      case 'critical':
        return <Zap size={20} />;
      default:
        return <Info size={20} />;
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'low':
        return 'blue';
      case 'medium':
        return 'yellow';
      case 'high':
        return 'orange';
      case 'critical':
        return 'red';
      default:
        return 'gray';
    }
  };

  const getEventEmoji = (eventType: string) => {
    switch (eventType) {
      case 'cyberattack':
        return '🔒';
      case 'government':
        return '🏛️';
      case 'taxes':
        return '💰';
      case 'newcoin':
        return '🪙';
      case 'market_boom':
        return '📈';
      case 'market_crash':
        return '📉';
      default:
        return '🌍';
    }
  };

  const formatTimeRemaining = () => {
    if (!event.end_time) return 'Неопределенно';
    
    const now = new Date();
    const endTime = new Date(event.end_time);
    const diff = endTime.getTime() - now.getTime();
    
    if (diff <= 0) return 'Завершено';
    
    const hours = Math.floor(diff / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    
    if (hours > 0) {
      return `${hours}ч ${minutes}м`;
    } else {
      return `${minutes}м`;
    }
  };

  return (
    <div className={`world-event-card severity-${getSeverityColor(event.severity)} ${event.is_active ? 'active' : 'inactive'}`}>
      <div className="event-header">
        <div className="event-icon">
          <span className="emoji-icon">{getEventEmoji(event.event_type)}</span>
        </div>
        <div className="event-info">
          <h3 className="event-title">{event.title}</h3>
          <div className="event-meta">
            <div className={`severity-badge severity-${getSeverityColor(event.severity)}`}>
              {getSeverityIcon(event.severity)}
              <span>{event.severity.toUpperCase()}</span>
            </div>
            {event.is_active && (
              <div className="active-badge">
                <div className="pulse-dot"></div>
                <span>Активно</span>
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="event-description">
        <p>{event.description}</p>
      </div>

      <div className="event-effect">
        <h4>Влияние на игру:</h4>
        <p className="effect-text">{event.effect_description}</p>
      </div>

      <div className="event-timing">
        <div className="timing-info">
          <Clock size={16} />
          <span className="timing-label">
            {event.is_active ? 'Осталось времени:' : 'Длительность:'}
          </span>
          <span className="timing-value">
            {event.is_active ? formatTimeRemaining() : 'Завершено'}
          </span>
        </div>
      </div>

      {event.is_active && (
        <div className="event-actions">
          <button className="mitigate-button" disabled>
            🛡️ Смягчить эффект
            <span className="coming-soon">(Скоро)</span>
          </button>
        </div>
      )}
    </div>
  );
};

export default WorldEventCard;

