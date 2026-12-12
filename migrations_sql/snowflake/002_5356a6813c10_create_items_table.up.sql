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
