# NEXUS Intelligence — Architecture Diagrams

## 1. Full Automation Flow
```mermaid
flowchart TD
    subgraph SOURCES["🌐 Data Sources"]
        A1[OpenSky API\nMilitary Flights]
        A2[NewsAPI\nLive News / OSINT]
        A3[CoinGecko\nCrypto Prices]
        A4[Etherscan\nWhale Wallets]
        A5[Yahoo Finance\nSensex / Nifty]
        A6[SEBI Data\nFII / DII Flows]
    end

    subgraph SCHEDULER["⚙️ Automation Engine - APScheduler every 30s"]
        B1[fetch_flights]
        B2[fetch_news]
        B3[fetch_crypto]
        B4[fetch_whales]
        B5[fetch_india_markets]
    end

    subgraph SERVICES["🧠 FastAPI Backend Services"]
        C1[Flight Service\nClassify aircraft type]
        C2[News Service\nNLP sentiment scoring]
        C3[Risk Engine\nGlobal tension score]
        C4[Whale Service\nTrack wallet moves]
        C5[India Intel Service\nState-level signals]
    end

    subgraph DATABASE["🗄️ PostgreSQL Database"]
        D1[(signals)]
        D2[(flights)]
        D3[(whale_trades)]
        D4[(india_states)]
        D5[(market_predictions)]
    end

    subgraph REALTIME["⚡ Real-Time Layer"]
        E1[WebSocket Manager\nBroadcast to all clients]
    end

    subgraph FRONTEND["💻 React Frontend"]
        F1[Terminal\n3D Globe + Flights]
        F2[Markets\nPrediction Cards]
        F3[Feed\nLive Signals]
        F4[Movers\nFast Markets]
        F5[India Hub\nNSE / BSE / States]
        F6[Alerts\nCustom Notifications]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B5
    B1 --> C1
    B2 --> C2
    B2 --> C3
    B3 --> C4
    B4 --> C4
    B5 --> C5
    C1 --> D2
    C2 --> D1
    C3 --> D5
    C4 --> D3
    C5 --> D4
    D1 --> E1
    D2 --> E1
    D3 --> E1
    D4 --> E1
    D5 --> E1
    E1 --> F1
    E1 --> F2
    E1 --> F3
    E1 --> F4
    E1 --> F5
    E1 --> F6
```

## 2. Database Schema
```mermaid
erDiagram
    SIGNALS {
        uuid id PK
        string title
        string source
        string category
        string severity
        float sentiment_score
        float risk_score
        string country
        string state
        timestamp detected_at
        timestamp created_at
    }
    FLIGHTS {
        uuid id PK
        string callsign
        string aircraft_type
        string category
        float latitude
        float longitude
        int altitude
        string country
        boolean is_military
        timestamp detected_at
    }
    WHALE_TRADES {
        uuid id PK
        string wallet_address
        string label
        float pnl_all_time
        float win_rate
        string trade_type
        float amount_usd
        string asset
        timestamp traded_at
    }
    INDIA_STATES {
        uuid id PK
        string state_name
        float risk_score
        string risk_level
        string dominant_sector
        float nse_impact_score
        float bse_impact_score
        string latest_event
        timestamp updated_at
    }
    MARKET_PREDICTIONS {
        uuid id PK
        string question
        string source
        float yes_probability
        float no_probability
        float volume_usd
        float detected_price
        float peak_price
        int seconds_to_move
        timestamp detected_at
    }
    ALERTS {
        uuid id PK
        uuid user_id FK
        string alert_type
        string condition
        boolean is_active
        timestamp created_at
    }
    USERS {
        uuid id PK
        string email
        string hashed_password
        string plan
        timestamp created_at
    }
    SIGNALS ||--o{ INDIA_STATES : "triggers"
    SIGNALS ||--o{ MARKET_PREDICTIONS : "linked to"
    WHALE_TRADES }o--|| MARKET_PREDICTIONS : "influences"
    USERS ||--o{ ALERTS : "creates"
    INDIA_STATES ||--o{ SIGNALS : "generates"
```

## 3. India Module Flow
```mermaid
flowchart TD
    subgraph INPUT["📥 India Data Inputs"]
        I1[NewsAPI\nIndia news]
        I2[Yahoo Finance\nSensex / Nifty 50]
        I3[SEBI Website\nFII / DII flows]
        I4[NSE India API\nSector data]
        I5[OpenSky\nIndian airspace]
    end

    subgraph PROCESSING["⚙️ India Intel Service"]
        P1[State News Classifier\nMap news to 28 states]
        P2[NLP Sentiment Engine\nHindi + English text]
        P3[Risk Score Calculator\nPer state 0-100]
        P4[Market Impact Mapper\nNews to NSE sector]
        P5[Flight Monitor\nIndian military flights]
    end

    subgraph DATABASE["🗄️ India Tables"]
        D1[(india_states\n28 rows live)]
        D2[(signals\nIndia-tagged)]
        D3[(market_predictions\nNSE/BSE linked)]
    end

    subgraph FRONTEND["💻 India Hub Page"]
        F1[India 3D Globe\nState risk heatmap]
        F2[State Drill-down\nClick any state]
        F3[NSE / BSE Live\nSector movements]
        F4[FII / DII Tracker\nForeign flows]
        F5[India Signals Feed\nFiltered for India]
        F6[State Alert System\nCustom per state]
    end

    I1 --> P1
    I1 --> P2
    I2 --> P4
    I3 --> P4
    I4 --> P4
    I5 --> P5
    P1 --> P3
    P2 --> P3
    P3 --> D1
    P4 --> D3
    P5 --> D2
    D1 --> F1
    D1 --> F2
    D2 --> F5
    D3 --> F3
    D3 --> F4
```