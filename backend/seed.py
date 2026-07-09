import asyncio
from sqlalchemy import text, create_engine
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

SEED_SQL = """
CREATE TABLE IF NOT EXISTS query_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    sql_query TEXT,
    execution_time REAL,
    cost TEXT,
    result_count INTEGER,
    safe INTEGER DEFAULT 1,
    risk_level TEXT DEFAULT 'SAFE',
    explanation TEXT,
    error TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS security_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    sql_query TEXT,
    reason TEXT,
    risk_level TEXT DEFAULT 'BLOCKED',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    price REAL
);

CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES products(id),
    customer_id INTEGER REFERENCES customers(id),
    quantity INTEGER NOT NULL,
    amount REAL NOT NULL,
    quarter TEXT,
    sale_date TEXT DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    warehouse TEXT,
    last_updated TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    contact_email TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER REFERENCES customers(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    total_amount REAL,
    status TEXT DEFAULT 'pending',
    order_date TEXT DEFAULT (datetime('now'))
);

INSERT OR IGNORE INTO customers (id, name, country) VALUES
    (1, 'Acme Corp', 'USA'),
    (2, 'GlobalTech', 'USA'),
    (3, 'EuroParts', 'Germany'),
    (4, 'AsiaTrade', 'China'),
    (5, 'LatinoSupply', 'Brazil'),
    (6, 'Mideast Goods', 'UAE'),
    (7, 'Nordic AB', 'Sweden'),
    (8, 'Pacific Ltd', 'Australia'),
    (9, 'Africa Imports', 'South Africa'),
    (10, 'Canada Wholesale', 'Canada');

INSERT OR IGNORE INTO products (id, name, category, price) VALUES
    (1, 'Lithium Battery 12V', 'battery', 89.99),
    (2, 'Lithium Battery 24V', 'battery', 149.99),
    (3, 'Lead Acid Battery 12V', 'battery', 59.99),
    (4, 'Solar Panel 100W', 'solar', 199.99),
    (5, 'Solar Panel 300W', 'solar', 399.99),
    (6, 'Inverter 1000W', 'inverter', 299.99),
    (7, 'Inverter 3000W', 'inverter', 599.99),
    (8, 'Charge Controller', 'controller', 129.99),
    (9, 'Wiring Kit', 'accessory', 49.99),
    (10, 'Mounting Bracket', 'accessory', 19.99);

INSERT OR IGNORE INTO sales (id, product_id, customer_id, quantity, amount, quarter, sale_date) VALUES
    (1, 1, 1, 100, 8999.00, 'Q1', '2024-01-15'),
    (2, 1, 2, 50, 4499.50, 'Q1', '2024-02-01'),
    (3, 2, 3, 30, 4499.70, 'Q1', '2024-01-20'),
    (4, 3, 1, 200, 11998.00, 'Q1', '2024-02-15'),
    (5, 4, 4, 150, 29998.50, 'Q1', '2024-03-01'),
    (6, 5, 5, 80, 31999.20, 'Q2', '2024-04-01'),
    (7, 1, 6, 120, 10798.80, 'Q2', '2024-04-15'),
    (8, 6, 2, 40, 11999.60, 'Q2', '2024-05-01'),
    (9, 7, 3, 25, 14999.75, 'Q2', '2024-05-15'),
    (10, 2, 4, 60, 8999.40, 'Q2', '2024-06-01'),
    (11, 3, 5, 180, 10798.20, 'Q3', '2024-07-01'),
    (12, 8, 1, 300, 38997.00, 'Q3', '2024-07-15'),
    (13, 4, 6, 90, 17999.10, 'Q3', '2024-08-01'),
    (14, 5, 7, 45, 17999.55, 'Q3', '2024-08-15'),
    (15, 9, 8, 500, 24995.00, 'Q3', '2024-09-01'),
    (16, 1, 9, 75, 6749.25, 'Q4', '2024-10-01'),
    (17, 6, 10, 35, 10499.65, 'Q4', '2024-10-15'),
    (18, 10, 1, 1000, 19990.00, 'Q4', '2024-11-01'),
    (19, 2, 2, 85, 12749.15, 'Q4', '2024-11-15'),
    (20, 3, 3, 160, 9598.40, 'Q4', '2024-12-01');

INSERT OR IGNORE INTO inventory (id, product_id, quantity, warehouse) VALUES
    (1, 1, 500, 'Warehouse A'),
    (2, 2, 200, 'Warehouse A'),
    (3, 3, 1000, 'Warehouse B'),
    (4, 4, 300, 'Warehouse A'),
    (5, 5, 150, 'Warehouse B'),
    (6, 6, 80, 'Warehouse A'),
    (7, 7, 40, 'Warehouse A'),
    (8, 8, 600, 'Warehouse B'),
    (9, 9, 2000, 'Warehouse C'),
    (10, 10, 5000, 'Warehouse C');

INSERT OR IGNORE INTO suppliers (id, name, country, contact_email) VALUES
    (1, 'PowerCell Inc', 'USA', 'sales@powercell.com'),
    (2, 'GreenEnergy Ltd', 'Germany', 'info@greenenergy.de'),
    (3, 'SunVolt Corp', 'China', 'contact@sunvolt.cn'),
    (4, 'BatteryWorld', 'USA', 'orders@batteryworld.com'),
    (5, 'EcoPower AB', 'Sweden', 'info@ecopower.se');

INSERT OR IGNORE INTO orders (id, customer_id, product_id, quantity, total_amount, status, order_date) VALUES
    (1, 1, 1, 50, 4499.50, 'delivered', '2024-01-10'),
    (2, 2, 3, 100, 5999.00, 'delivered', '2024-01-15'),
    (3, 3, 2, 20, 2999.80, 'shipped', '2024-02-01'),
    (4, 4, 4, 75, 14999.25, 'delivered', '2024-02-10'),
    (5, 5, 5, 30, 11999.70, 'processing', '2024-03-01'),
    (6, 1, 6, 15, 4499.85, 'pending', '2024-03-15'),
    (7, 6, 8, 200, 25998.00, 'delivered', '2024-04-01'),
    (8, 7, 9, 1000, 49990.00, 'shipped', '2024-04-15'),
    (9, 8, 1, 80, 7199.20, 'processing', '2024-05-01'),
    (10, 10, 7, 10, 5999.90, 'pending', '2024-05-15');
"""


def seed_database():
    engine = create_engine(settings.database_url_sync)
    logger.info("Seeding database...")
    with engine.begin() as conn:
        for statement in SEED_SQL.split(";"):
            stmt = statement.strip()
            if stmt:
                conn.execute(text(stmt))
    logger.info("Database seeded successfully.")
    engine.dispose()


if __name__ == "__main__":
    seed_database()
