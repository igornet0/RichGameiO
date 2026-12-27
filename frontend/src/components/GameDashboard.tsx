import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { TonConnectButton, useTonConnectUI } from '@tonconnect/ui-react';
import { 
  Coins, 
  ShoppingBag, 
  Building2, 
  Globe, 
  TrendingUp,
  Wallet,
  RefreshCw
} from 'lucide-react';
import { useGameStore } from '../store/gameStore';
import ItemCard from './ItemCard';
import BusinessCard from './BusinessCard';
import WorldEventCard from './WorldEventCard';
import StatsCard from './StatsCard';

const GameDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'items' | 'businesses' | 'events'>('items');
  const [tonConnectUI] = useTonConnectUI();
  
  const {
    user,
    items,
    businesses,
    worldEvents,
    ownedItems,
    ownedBusinesses,
    isLoading,
    error,
    setItems,
    setBusinesses,
    setWorldEvents,
    collectProfits,
  } = useGameStore();

  // Fetch game data
  const { data: itemsData } = useQuery({
    queryKey: ['items'],
    queryFn: async () => {
      const response = await fetch('/api/game/items');
      if (!response.ok) throw new Error('Failed to fetch items');
      return response.json();
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  const { data: businessesData } = useQuery({
    queryKey: ['businesses'],
    queryFn: async () => {
      const response = await fetch('/api/game/businesses');
      if (!response.ok) throw new Error('Failed to fetch businesses');
      return response.json();
    },
    staleTime: 5 * 60 * 1000,
  });

  const { data: eventsData, refetch: refetchEvents } = useQuery({
    queryKey: ['events'],
    queryFn: async () => {
      const response = await fetch('/api/events/current');
      if (!response.ok) throw new Error('Failed to fetch events');
      return response.json();
    },
    refetchInterval: 30 * 1000, // Refresh every 30 seconds
  });

  useEffect(() => {
    if (itemsData) setItems(itemsData);
  }, [itemsData, setItems]);

  useEffect(() => {
    if (businessesData) setBusinesses(businessesData);
  }, [businessesData, setBusinesses]);

  useEffect(() => {
    if (eventsData) setWorldEvents(eventsData);
  }, [eventsData, setWorldEvents]);

  const handleCollectProfits = async () => {
    try {
      await collectProfits();
    } catch (error) {
      console.error('Failed to collect profits:', error);
    }
  };

  const calculateTotalProfitPerHour = () => {
    return items.reduce((total, item) => {
      const owned = ownedItems[item.id] || 0;
      return total + (item.profit_per_hour * owned);
    }, 0);
  };

  const calculateTotalItemsOwned = () => {
    return Object.values(ownedItems).reduce((total, quantity) => total + quantity, 0);
  };

  const calculateTotalBusinessesOwned = () => {
    return Object.keys(ownedBusinesses).length;
  };

  if (error) {
    return (
      <div className="error-container">
        <p className="error-message">❌ {error}</p>
        <button onClick={() => window.location.reload()}>Перезагрузить</button>
      </div>
    );
  }

  return (
    <div className="game-dashboard">
      {/* Stats Section */}
      <div className="stats-grid">
        <StatsCard
          icon={<Coins />}
          title="Баланс"
          value={user?.balance_rcoin?.toLocaleString() || '0'}
          subtitle="RCOIN"
          color="gold"
        />
        <StatsCard
          icon={<TrendingUp />}
          title="Доход в час"
          value={calculateTotalProfitPerHour().toLocaleString()}
          subtitle="RCOIN/час"
          color="green"
        />
        <StatsCard
          icon={<ShoppingBag />}
          title="Предметы"
          value={calculateTotalItemsOwned().toString()}
          subtitle="в собственности"
          color="blue"
        />
        <StatsCard
          icon={<Building2 />}
          title="Бизнесы"
          value={calculateTotalBusinessesOwned().toString()}
          subtitle="во владении"
          color="purple"
        />
      </div>

      {/* Action Buttons */}
      <div className="action-buttons">
        <button 
          className="collect-button"
          onClick={handleCollectProfits}
          disabled={isLoading}
        >
          <RefreshCw className={isLoading ? 'spinning' : ''} />
          Собрать прибыль
        </button>
        
        <div className="wallet-section">
          <Wallet size={20} />
          <TonConnectButton />
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="tab-navigation">
        <button
          className={`tab-button ${activeTab === 'items' ? 'active' : ''}`}
          onClick={() => setActiveTab('items')}
        >
          <ShoppingBag size={20} />
          Магазин
        </button>
        <button
          className={`tab-button ${activeTab === 'businesses' ? 'active' : ''}`}
          onClick={() => setActiveTab('businesses')}
        >
          <Building2 size={20} />
          Бизнесы
        </button>
        <button
          className={`tab-button ${activeTab === 'events' ? 'active' : ''}`}
          onClick={() => setActiveTab('events')}
        >
          <Globe size={20} />
          События
        </button>
      </div>

      {/* Content Sections */}
      <div className="content-section">
        {activeTab === 'items' && (
          <div className="items-grid">
            {items.map((item) => (
              <ItemCard
                key={item.id}
                item={item}
                owned={ownedItems[item.id] || 0}
                canAfford={!user || user.balance_rcoin >= item.price}
              />
            ))}
          </div>
        )}

        {activeTab === 'businesses' && (
          <div className="businesses-grid">
            {businesses.map((business) => (
              <BusinessCard
                key={business.id}
                business={business}
                owned={!!ownedBusinesses[business.id]}
                canAfford={!user || user.balance_rcoin >= business.base_price}
              />
            ))}
          </div>
        )}

        {activeTab === 'events' && (
          <div className="events-grid">
            {worldEvents.map((event) => (
              <WorldEventCard key={event.id} event={event} />
            ))}
            {worldEvents.length === 0 && (
              <div className="no-events">
                <Globe size={48} />
                <p>Нет активных мировых событий</p>
                <button onClick={() => refetchEvents()}>
                  <RefreshCw size={16} />
                  Обновить
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default GameDashboard;

