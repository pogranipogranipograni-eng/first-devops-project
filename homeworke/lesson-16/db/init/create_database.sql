-- Type the password at launch. Do not put it in this file.
--   sudo -u postgres psql -d postgres \
--     -v haslo_app='password-here' \
--     -f db/init/create_database.sql

CREATE ROLE blog_app LOGIN PASSWORD :'haslo_app';

CREATE DATABASE blog
    WITH OWNER blog_app
         ENCODING 'UTF8';

REVOKE ALL ON DATABASE blog FROM PUBLIC;
GRANT CONNECT ON DATABASE blog TO blog_app;

\c blog

REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO blog_app;






