-- Running downgrade 0001_init_database -> 

DELETE FROM alembic_version WHERE alembic_version.version_num = '0001_init_database';
