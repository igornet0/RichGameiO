import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';

export interface User {
  id: number;
  username: string;
  balance_rcoin: number;
  wallet_address?: string;
  created_at: string;
}

export interface GameItem {
  id: number;
  name: string;
  price: number;
  profit_per_hour: number;
  category: string;
  description?: string;
  image_url?: string;
}

export interface Business {
  id: number;
  name: string;
  profit_multiplier: number;
  tax_rate: number;
  base_price: number;
  required_items?: Record<string, number>;
  description?: string;
}

export interface WorldEvent {
  id: number;
  event_type: string;
  title: string;
  description: string;
  effect_description: string;
  start_time: string;
  end_time?: string;
  is_active: boolean;
  severity: 'low' | 'medium' | 'high' | 'critical';
}

interface GameState {
  // User state
  user: User | null;
  isAuthenticated: boolean;
  
  // Game data
  items: GameItem[];
  businesses: Business[];
  worldEvents: WorldEvent[];
  
  // User's game state
  ownedItems: Record<number, number>; // itemId -> quantity
  ownedBusinesses: Record<number, { level: number; last_collected: string }>;
  
  // UI state
  isLoading: boolean;
  error: string | null;
  
  // Actions
  setUser: (user: User | null) => void;
  setAuthenticated: (isAuthenticated: boolean) => void;
  setItems: (items: GameItem[]) => void;
  setBusinesses: (businesses: Business[]) => void;
  setWorldEvents: (events: WorldEvent[]) => void;
  addOwnedItem: (itemId: number, quantity: number) => void;
  addOwnedBusiness: (businessId: number) => void;
  updateBalance: (newBalance: number) => void;
  setLoading: (isLoading: boolean) => void;
  setError: (error: string | null) => void;
  
  // Game actions
  buyItem: (itemId: number, quantity?: number) => Promise<void>;
  investInBusiness: (businessId: number) => Promise<void>;
  collectProfits: () => Promise<void>;
}

export const useGameStore = create<GameState>()(
  devtools(
    persist(
      (set, get) => ({
        // Initial state
        user: null,
        isAuthenticated: false,
        items: [],
        businesses: [],
        worldEvents: [],
        ownedItems: {},
        ownedBusinesses: {},
        isLoading: false,
        error: null,
        
        // Actions
        setUser: (user) => set({ user }),
        setAuthenticated: (isAuthenticated) => set({ isAuthenticated }),
        setItems: (items) => set({ items }),
        setBusinesses: (businesses) => set({ businesses }),
        setWorldEvents: (worldEvents) => set({ worldEvents }),
        
        addOwnedItem: (itemId, quantity) =>
          set((state) => ({
            ownedItems: {
              ...state.ownedItems,
              [itemId]: (state.ownedItems[itemId] || 0) + quantity,
            },
          })),
          
        addOwnedBusiness: (businessId) =>
          set((state) => ({
            ownedBusinesses: {
              ...state.ownedBusinesses,
              [businessId]: {
                level: 1,
                last_collected: new Date().toISOString(),
              },
            },
          })),
          
        updateBalance: (newBalance) =>
          set((state) => ({
            user: state.user ? { ...state.user, balance_rcoin: newBalance } : null,
          })),
          
        setLoading: (isLoading) => set({ isLoading }),
        setError: (error) => set({ error }),
        
        // Game actions
        buyItem: async (itemId, quantity = 1) => {
          const { user, items } = get();
          if (!user) throw new Error('User not authenticated');
          
          const item = items.find(i => i.id === itemId);
          if (!item) throw new Error('Item not found');
          
          const totalCost = item.price * quantity;
          if (user.balance_rcoin < totalCost) {
            throw new Error('Insufficient balance');
          }
          
          set({ isLoading: true, error: null });
          
          try {
            const response = await fetch(`/api/game/items/${itemId}/buy`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ quantity }),
            });
            
            if (!response.ok) throw new Error('Purchase failed');
            
            const result = await response.json();
            
            if (result.success) {
              get().addOwnedItem(itemId, quantity);
              get().updateBalance(user.balance_rcoin - totalCost);
            }
          } catch (error) {
            set({ error: (error as Error).message });
            throw error;
          } finally {
            set({ isLoading: false });
          }
        },
        
        investInBusiness: async (businessId) => {
          const { user, businesses } = get();
          if (!user) throw new Error('User not authenticated');
          
          const business = businesses.find(b => b.id === businessId);
          if (!business) throw new Error('Business not found');
          
          if (user.balance_rcoin < business.base_price) {
            throw new Error('Insufficient balance');
          }
          
          set({ isLoading: true, error: null });
          
          try {
            const response = await fetch(`/api/game/businesses/${businessId}/invest`, {
              method: 'POST',
            });
            
            if (!response.ok) throw new Error('Investment failed');
            
            const result = await response.json();
            
            if (result.success) {
              get().addOwnedBusiness(businessId);
              get().updateBalance(user.balance_rcoin - business.base_price);
            }
          } catch (error) {
            set({ error: (error as Error).message });
            throw error;
          } finally {
            set({ isLoading: false });
          }
        },
        
        collectProfits: async () => {
          const { user } = get();
          if (!user) throw new Error('User not authenticated');
          
          set({ isLoading: true, error: null });
          
          try {
            const response = await fetch('/api/business/collect-profits', {
              method: 'POST',
            });
            
            if (!response.ok) throw new Error('Failed to collect profits');
            
            const result = await response.json();
            
            if (result.success) {
              get().updateBalance(user.balance_rcoin + result.net_profit);
            }
          } catch (error) {
            set({ error: (error as Error).message });
            throw error;
          } finally {
            set({ isLoading: false });
          }
        },
      }),
      {
        name: 'richgameio-storage',
        partialize: (state) => ({
          user: state.user,
          isAuthenticated: state.isAuthenticated,
          ownedItems: state.ownedItems,
          ownedBusinesses: state.ownedBusinesses,
        }),
      }
    ),
    {
      name: 'richgameio-store',
    }
  )
);

