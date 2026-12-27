-- RichGameiO PostgreSQL Database Initialization

-- Create database extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    wallet_address VARCHAR(100) UNIQUE,
    balance_rcoin INTEGER DEFAULT 1000 NOT NULL,
    telegram_id BIGINT UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Create items table
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    price INTEGER NOT NULL,
    profit_per_hour INTEGER NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    image_url VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE
);

-- Create businesses table
CREATE TABLE IF NOT EXISTS businesses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    profit_multiplier DECIMAL(4,2) NOT NULL,
    tax_rate DECIMAL(4,2) DEFAULT 0.0,
    base_price INTEGER NOT NULL,
    required_items JSONB,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE
);

-- Create user_items table
CREATE TABLE IF NOT EXISTS user_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    item_id INTEGER REFERENCES items(id) ON DELETE CASCADE,
    quantity INTEGER DEFAULT 1 NOT NULL,
    purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, item_id)
);

-- Create user_businesses table
CREATE TABLE IF NOT EXISTS user_businesses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    business_id INTEGER REFERENCES businesses(id) ON DELETE CASCADE,
    level INTEGER DEFAULT 1 NOT NULL,
    purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_profit_collected TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, business_id)
);

-- Create portfolios table
CREATE TABLE IF NOT EXISTS portfolios (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE UNIQUE,
    assets JSONB DEFAULT '{}',
    total_value_rcoin INTEGER DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create world_events table
CREATE TABLE IF NOT EXISTS world_events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    effect_data JSONB NOT NULL,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Insert default items
INSERT INTO items (name, price, profit_per_hour, category, description) VALUES
('phone', 100, 10, 'electronics', 'Smartphone for basic mining'),
('mining station', 2500, 20, 'mining', 'Professional mining rig'),
('car', 5000, 40, 'transport', 'Vehicle for taxi business'),
('parking', 3000, 50, 'real_estate', 'Parking space for rental income'),
('garage', 5000, 60, 'real_estate', 'Garage for vehicle storage'),
('room', 10000, 80, 'real_estate', 'Room for rental income'),
('flat', 15000, 100, 'real_estate', 'Apartment for rental income'),
('house', 20000, 150, 'real_estate', 'House for maximum rental income'),
('friends', 0, 0, 'social', 'Network connections')
ON CONFLICT (name) DO NOTHING;

-- Insert default businesses
INSERT INTO businesses (name, profit_multiplier, tax_rate, base_price, required_items, description) VALUES
('miningfarm phone', 1.2, 0.0, 50, '{"phone": 100}', 'Mobile mining operation'),
('miningfarm', 1.5, 0.05, 500, '{"mining station": 100}', 'Professional mining farm'),
('taxi', 1.8, 0.10, 1500, '{"car": 100}', 'Taxi service business'),
('office', 2.0, 0.15, 3000, '{"flat": 10}', 'Office space business'),
('restaurant', 2.5, 0.15, 5000, '{"room": 10}', 'Restaurant chain'),
('bank', 2.0, 0.10, 10000, '{"house": 2}', 'Banking institution'),
('crypto exchange', 1.0, 0.0, 0, '{"friends": 10}', 'Cryptocurrency exchange platform')
ON CONFLICT (name) DO NOTHING;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_wallet_address ON users(wallet_address);
CREATE INDEX IF NOT EXISTS idx_user_items_user_id ON user_items(user_id);
CREATE INDEX IF NOT EXISTS idx_user_businesses_user_id ON user_businesses(user_id);
CREATE INDEX IF NOT EXISTS idx_world_events_active ON world_events(is_active);
CREATE INDEX IF NOT EXISTS idx_world_events_start_time ON world_events(start_time);

-- Create a function to update last_active timestamp
CREATE OR REPLACE FUNCTION update_last_active()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_active = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update last_active
CREATE TRIGGER update_user_last_active
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_last_active();

COMMIT;

