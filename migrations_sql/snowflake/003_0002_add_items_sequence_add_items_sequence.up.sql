-- Running upgrade 5356a6813c10 -> 0002_add_items_sequence

CREATE SEQUENCE IF NOT EXISTS items_id_seq START = 1 INCREMENT = 1;

UPDATE alembic_version SET version_num='0002_add_items_sequence' WHERE alembic_version.version_num = '5356a6813c10';
