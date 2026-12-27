import React from 'react';
import { Building2, Coins, TrendingUp, Percent, CheckCircle } from 'lucide-react';
import { Business, useGameStore } from '../store/gameStore';

interface BusinessCardProps {
  business: Business;
  owned: boolean;
  canAfford: boolean;
}

const BusinessCard: React.FC<BusinessCardProps> = ({ business, owned, canAfford }) => {
  const { investInBusiness, isLoading } = useGameStore();

  const handleInvest = async () => {
    try {
      await investInBusiness(business.id);
    } catch (error) {
      console.error('Failed to invest in business:', error);
    }
  };

  const getBusinessIcon = (name: string) => {
    if (name.includes('mining')) return '⛏️';
    if (name.includes('taxi')) return '🚕';
    if (name.includes('restaurant')) return '🍽️';
    if (name.includes('bank')) return '🏦';
    if (name.includes('exchange')) return '💱';
    return '🏢';
  };

  const getSeverityColor = (taxRate: number) => {
    if (taxRate === 0) return 'green';
    if (taxRate <= 0.1) return 'yellow';
    if (taxRate <= 0.15) return 'orange';
    return 'red';
  };

  return (
    <div className={`business-card ${!canAfford && !owned ? 'disabled' : ''} ${owned ? 'owned' : ''}`}>
      <div className="business-header">
        <div className="business-icon">
          <span className="emoji-icon">{getBusinessIcon(business.name)}</span>
        </div>
        <div className="business-info">
          <h3 className="business-name">{business.name}</h3>
          {owned && (
            <div className="owned-indicator">
              <CheckCircle size={16} />
              <span>Во владении</span>
            </div>
          )}
        </div>
      </div>

      <div className="business-description">
        <p>{business.description || 'Описание отсутствует'}</p>
      </div>

      <div className="business-stats">
        <div className="stat">
          <Coins size={16} />
          <span className="stat-label">Цена:</span>
          <span className="stat-value price">{business.base_price.toLocaleString()} RCOIN</span>
        </div>
        
        <div className="stat">
          <TrendingUp size={16} />
          <span className="stat-label">Множитель:</span>
          <span className="stat-value multiplier">×{business.profit_multiplier}</span>
        </div>
        
        <div className="stat">
          <Percent size={16} />
          <span className="stat-label">Налог:</span>
          <span className={`stat-value tax tax-${getSeverityColor(business.tax_rate)}`}>
            {(business.tax_rate * 100).toFixed(1)}%
          </span>
        </div>
      </div>

      {business.required_items && (
        <div className="required-items">
          <h4>Требуемые предметы:</h4>
          <div className="requirements-list">
            {Object.entries(business.required_items).map(([item, quantity]) => (
              <div key={item} className="requirement">
                <span className="requirement-item">{item}</span>
                <span className="requirement-quantity">×{quantity}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="business-potential">
        <span className="potential-label">Потенциальная прибыль:</span>
        <span className="potential-value">
          Зависит от ваших предметов
        </span>
      </div>

      <button
        className={`invest-button ${!canAfford && !owned ? 'disabled' : ''} ${owned ? 'owned' : ''}`}
        onClick={handleInvest}
        disabled={(!canAfford && !owned) || isLoading || owned}
      >
        <Building2 size={16} />
        {owned ? 'Уже инвестировано' : isLoading ? 'Инвестирование...' : 'Инвестировать'}
      </button>
    </div>
  );
};

export default BusinessCard;

