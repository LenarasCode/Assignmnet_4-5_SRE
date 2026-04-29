CREATE DATABASE orders;
\c orders;
CREATE TABLE orders (id SERIAL PRIMARY KEY, product_id INT, quantity INT);