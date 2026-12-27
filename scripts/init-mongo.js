// RichGameiO MongoDB Database Initialization

// Switch to richgameio database
db = db.getSiblingDB('richgameio');

// Create collections with validation
db.createCollection('game_analytics', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "event_type", "timestamp"],
      properties: {
        user_id: {
          bsonType: "int",
          description: "User ID must be an integer"
        },
        event_type: {
          bsonType: "string",
          enum: ["item_purchase", "business_investment", "profit_collection", "login", "logout"],
          description: "Event type must be one of the predefined values"
        },
        timestamp: {
          bsonType: "date",
          description: "Timestamp must be a date"
        },
        data: {
          bsonType: "object",
          description: "Additional event data"
        }
      }
    }
  }
});

db.createCollection('market_data', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["symbol", "price", "timestamp"],
      properties: {
        symbol: {
          bsonType: "string",
          description: "Cryptocurrency symbol"
        },
        price: {
          bsonType: "double",
          description: "Current price"
        },
        timestamp: {
          bsonType: "date",
          description: "Price timestamp"
        },
        volume: {
          bsonType: "double",
          description: "Trading volume"
        },
        change_24h: {
          bsonType: "double",
          description: "24h price change"
        }
      }
    }
  }
});

db.createCollection('game_sessions', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "start_time"],
      properties: {
        user_id: {
          bsonType: "int",
          description: "User ID"
        },
        start_time: {
          bsonType: "date",
          description: "Session start time"
        },
        end_time: {
          bsonType: "date",
          description: "Session end time"
        },
        actions: {
          bsonType: "array",
          description: "Actions performed during session"
        },
        ip_address: {
          bsonType: "string",
          description: "User IP address"
        },
        user_agent: {
          bsonType: "string",
          description: "User agent string"
        }
      }
    }
  }
});

// Create indexes for better performance
db.game_analytics.createIndex({ "user_id": 1, "timestamp": -1 });
db.game_analytics.createIndex({ "event_type": 1, "timestamp": -1 });
db.market_data.createIndex({ "symbol": 1, "timestamp": -1 });
db.game_sessions.createIndex({ "user_id": 1, "start_time": -1 });

// Insert sample market data
db.market_data.insertMany([
  {
    symbol: "RCOIN",
    price: 1.0,
    timestamp: new Date(),
    volume: 1000000,
    change_24h: 0.0
  },
  {
    symbol: "BTC",
    price: 45000.0,
    timestamp: new Date(),
    volume: 2500000000,
    change_24h: 2.5
  },
  {
    symbol: "ETH",
    price: 3000.0,
    timestamp: new Date(),
    volume: 1500000000,
    change_24h: 1.8
  },
  {
    symbol: "TON",
    price: 2.5,
    timestamp: new Date(),
    volume: 50000000,
    change_24h: 5.2
  }
]);

// Create user for application
db.createUser({
  user: "richgameio_app",
  pwd: "richgameio_app_password",
  roles: [
    {
      role: "readWrite",
      db: "richgameio"
    }
  ]
});

print("MongoDB initialization completed successfully!");
print("Created collections: game_analytics, market_data, game_sessions");
print("Created indexes for optimal performance");
print("Inserted sample market data");
print("Created application user: richgameio_app");

