DROP TABLE IF EXISTS properties;
DROP TABLE IF EXISTS inquiries;
DROP TABLE IF EXISTS saved_properties;

CREATE TABLE properties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company_name TEXT NOT NULL,
    location TEXT NOT NULL,
    address TEXT,
    rent_price INTEGER DEFAULT 0 CHECK (rent_price >= 0),
    price_display TEXT DEFAULT 'See original listing',
    bedrooms INTEGER DEFAULT 0 CHECK (bedrooms >= 0),
    bathrooms INTEGER DEFAULT 0 CHECK (bathrooms >= 0),
    parking TEXT,
    pet_policy TEXT,
    amenities TEXT,
    description TEXT,
    image_url TEXT,
    source_url TEXT NOT NULL,
    availability TEXT DEFAULT 'Check source',
    source_type TEXT DEFAULT 'verified_public_source',
    last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE inquiries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    matched_property_ids TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE saved_properties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    property_id INTEGER NOT NULL,
    user_label TEXT DEFAULT 'demo_user',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (property_id) REFERENCES properties(id)
);

CREATE INDEX idx_properties_location ON properties(location);
CREATE INDEX idx_properties_rent ON properties(rent_price);
CREATE INDEX idx_properties_bedrooms ON properties(bedrooms);
CREATE INDEX idx_properties_company ON properties(company_name);
CREATE INDEX idx_properties_source_type ON properties(source_type);
