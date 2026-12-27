import React from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { TonConnectUIProvider } from '@tonconnect/ui-react';
import GameDashboard from './components/GameDashboard';
import { useGameStore } from './store/gameStore';
import './App.css';

const queryClient = new QueryClient();

// TON Connect manifest URL
const manifestUrl = 'http://localhost:8000/api/wallet/manifest';

function App() {
  const { user } = useGameStore();

  return (
    <QueryClientProvider client={queryClient}>
      <TonConnectUIProvider manifestUrl={manifestUrl}>
        <div className="App">
          <header className="app-header">
            <div className="header-content">
              <h1>🎮 RichGameiO</h1>
              <p>Виртуальный Миллионер</p>
              {user && (
                <div className="user-info">
                  <span>Добро пожаловать, {user.username}!</span>
                  <span className="balance">{user.balance_rcoin.toLocaleString()} RCOIN</span>
                </div>
              )}
            </div>
          </header>
          
          <main className="main-content">
            <GameDashboard />
          </main>
          
          <footer className="app-footer">
            <p>&copy; 2024 RichGameiO - Блокчейн Экономическая Стратегия</p>
          </footer>
        </div>
      </TonConnectUIProvider>
    </QueryClientProvider>
  );
}

export default App;