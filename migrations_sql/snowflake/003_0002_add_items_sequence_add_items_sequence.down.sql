-- Running downgrade 0002_add_items_sequence -> 5356a6813c10

DROP SEQUENCE IF EXISTS items_id_seq;

UPDATE alembic_version SET version_num='5356a6813c10' WHERE alembic_version.version_num = '0002_add_items_sequence';
