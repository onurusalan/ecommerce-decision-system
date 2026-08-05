-- Logical warehouse model. The Python pipeline materialises these tables in SQLite.
-- Grain: one source transaction line per fact row.

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    calendar_date TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month_number INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    year_month TEXT NOT NULL,
    week_number INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    is_weekend INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE dim_product (
    product_key INTEGER PRIMARY KEY,
    stock_code TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL
);

CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id INTEGER UNIQUE
);

CREATE TABLE dim_country (
    country_key INTEGER PRIMARY KEY,
    country TEXT NOT NULL UNIQUE
);

CREATE TABLE fact_transactions (
    transaction_line_key INTEGER PRIMARY KEY,
    invoice_no TEXT NOT NULL,
    invoice_timestamp TEXT NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    product_key INTEGER NOT NULL REFERENCES dim_product(product_key),
    customer_key INTEGER NOT NULL REFERENCES dim_customer(customer_key),
    country_key INTEGER NOT NULL REFERENCES dim_country(country_key),
    quantity REAL NOT NULL,
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    gross_sales_amount REAL NOT NULL,
    cancellation_amount REAL NOT NULL,
    adjustment_amount REAL NOT NULL,
    net_sales_amount REAL NOT NULL,
    commercial_units REAL NOT NULL,
    analysis_status TEXT NOT NULL CHECK (analysis_status IN ('sale', 'cancellation', 'adjustment')),
    source_sheet TEXT NOT NULL,
    source_row INTEGER NOT NULL
);
