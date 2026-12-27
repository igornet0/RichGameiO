import React from 'react';
import { ShoppingCart, Coins, TrendingUp } from 'lucide-react';
import { GameItem, useGameStore } from '../store/gameStore';

interface ItemCardProps {
  item: GameItem;
  owned: number;
  canAfford: boolean;
}

const ItemCard: React.FC<ItemCardProps> = ({ item, owned, canAfford }) => {
  const { buyItem, isLoading } = useGameStore();

  const handleBuy = async () => {
    try {
      await buyItem(item.id);
    } catch (error) {
      console.error('Failed to buy item:', error);
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'electronics':
        return '📱';
      case 'mining':
        return '⛏️';
      case 'transport':
        return '🚗';
      case 'real_estate':
        return '🏠';
      default:
        return '📦';
    }
  };

  const getCategoryColor = (category: string) => {
    switch (category) {
      case 'electronics':
        return 'blue';
      case 'mining':
        return 'orange';
      case 'transport':
        return 'green';
      case 'real_estate':
        return 'purple';
      default:
        return 'gray';
    }
  };

  return (
    <div className={`item-card ${!canAfford ? 'disabled' : ''}`}>
      <div className="item-header">
        <div className="item-icon">
          {item.image_url ? (
            <img src={item.image_url} alt={item.name} />
          ) : (
            <span className="emoji-icon">{getCategoryIcon(item.category)}</span>
          )}
        </div>
        <div className="item-info">
          <h3 className="item-name">{item.name}</h3>
          <span className={`item-category category-${getCategoryColor(item.category)}`}>
            {item.category}
          </span>
        </div>
        {owned > 0 && (
          <div className="owned-badge">
            {owned}
          </div>
        )}
      </div>

      <div className="item-description">
        <p>{item.description || 'Описание отсутствует'}</p>
      </div>

      <div className="item-stats">
        <div className="stat">
          <Coins size={16} />
          <span className="stat-label">Цена:</span>
          <span className="stat-value price">{item.price.toLocaleString()} RCOIN</span>
        </div>
        <div className="stat">
          <TrendingUp size={16} />
          <span className="stat-label">Доход:</span>
          <span className="stat-value profit">{item.profit_per_hour.toLocaleString()} RCOIN/ч</span>
        </div>
      </div>

      <div className="item-roi">
        <span className="roi-label">ROI:</span>
        <span className="roi-value">
          {((item.profit_per_hour * 24 * 30) / item.price * 100).toFixed(1)}% / месяц
        </span>
      </div>

      <button
        className={`buy-button ${!canAfford ? 'disabled' : ''}`}
        onClick={handleBuy}
        disabled={!canAfford || isLoading}
      >
        <ShoppingCart size={16} />
        {isLoading ? 'Покупка...' : 'Купить'}
      </button>
    </div>
  );
};

export default ItemCard;

