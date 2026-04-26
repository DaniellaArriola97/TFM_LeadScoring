-- Crear tabla para proyectos raw
CREATE TABLE IF NOT EXISTS projects_raw (
    id SERIAL PRIMARY KEY,
    project_id TEXT,
    project_name TEXT,
    country_code TEXT,
    country_name TEXT,
    sector TEXT,
    status TEXT,
    fiscal_year INT,
    total_amount NUMERIC,
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Crear tabla para indicadores macroeconómicos
CREATE TABLE IF NOT EXISTS country_indicators (
    id SERIAL PRIMARY KEY,
    country_code TEXT,
    year INT,
    gdp NUMERIC,
    population NUMERIC,
    gdp_per_capita NUMERIC,
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
