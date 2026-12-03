CREATE TABLE IF NOT EXISTS productos (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    marca VARCHAR(100),
    modelo VARCHAR(100),
    categoria VARCHAR(100),
    costo_compra NUMERIC(12,2) NOT NULL
        CHECK (costo_compra >= 0),
    stock INTEGER DEFAULT 0 CHECK (stock >= 0),
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS competidores (
    id_competidor SERIAL PRIMARY KEY,
    id_producto INTEGER NOT NULL
        REFERENCES productos(id_producto),
    titulo VARCHAR(250) NOT NULL,
    precio NUMERIC(12,2) NOT NULL CHECK (precio > 0),
    url TEXT,
    origen VARCHAR(30) DEFAULT 'Manual',
    fecha_consulta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS analisis (
    id_analisis SERIAL PRIMARY KEY,
    id_producto INTEGER NOT NULL
        REFERENCES productos(id_producto),
    precio_venta NUMERIC(12,2) NOT NULL
        CHECK (precio_venta > 0),
    costo_compra NUMERIC(12,2) NOT NULL,
    cargos_venta NUMERIC(12,2) NOT NULL,
    costo_envio NUMERIC(12,2) DEFAULT 0,
    otros_gastos NUMERIC(12,2) DEFAULT 0,
    ganancia NUMERIC(12,2) NOT NULL,
    margen NUMERIC(12,2) NOT NULL,
    precio_promedio NUMERIC(12,2),
    posicionamiento VARCHAR(30),
    recomendacion TEXT,
    fecha_analisis TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tarifas_envio (

    id_tarifa SERIAL PRIMARY KEY,

    peso_min NUMERIC(10,3) NOT NULL,

    peso_max NUMERIC(10,3) NOT NULL,

    precio_min NUMERIC(12,2) NOT NULL,

    precio_max NUMERIC(12,2) NOT NULL,

    costo_envio NUMERIC(12,2) NOT NULL,

    reputacion VARCHAR(50) NOT NULL,

    fuente TEXT,

    verificada BOOLEAN DEFAULT FALSE,

    CHECK (peso_max > peso_min),

    CHECK (precio_max > precio_min),

    CHECK (costo_envio >= 0),

    UNIQUE (
        peso_min, peso_max,
        precio_min, precio_max,
        reputacion
    )
);