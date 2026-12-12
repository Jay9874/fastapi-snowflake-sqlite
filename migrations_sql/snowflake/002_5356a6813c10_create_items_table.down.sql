-- Running downgrade 5356a6813c10 -> 0001_init_database

DROP TABLE items;

UPDATE alembic_version SET version_num='0001_init_database' WHERE alembic_version.version_num = '5356a6813c10';
