CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 0001_init_database

CREATE SCHEMA IF NOT EXISTS "PUBLIC";

INSERT INTO alembic_version (version_num) VALUES ('0001_init_database');

-- Running upgrade 0001_init_database -> 5356a6813c10

CREATE TABLE items (
    created_at TIMESTAMP_TZ NOT NULL, 
    updated_at TIMESTAMP_TZ NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    description VARCHAR(500), 
    price FLOAT NOT NULL, 
    is_active BOOLEAN NOT NULL, 
    id INTEGER NOT NULL AUTOINCREMENT, 
    PRIMARY KEY (id)
);

UPDATE alembic_version SET version_num='5356a6813c10' WHERE alembic_version.version_num = '0001_init_database';

-- Running upgrade 5356a6813c10 -> 0002_add_items_sequence

CREATE SEQUENCE IF NOT EXISTS items_id_seq START = 1 INCREMENT = 1;

UPDATE alembic_version SET version_num='0002_add_items_sequence' WHERE alembic_version.version_num = '5356a6813c10';
