CREATE TABLE other_stock
(
    stock_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    description TEXT,
    price INTEGER NOT NULL
);

CREATE TABLE wedding_rings
(
    stock_id integer PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price INTEGER
);

CREATE TABLE wedding_ring_orders
(
    stock_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_email TEXT NOT NULL,
    size INTEGER NOT NULL,
    metal TEXT NOT NULL,
    model TEXT NOT NULL,
    price INTEGER
);

CREATE TABLE customers
(
    email TEXT NOT NULL PRIMARY KEY,
    password TEXT NOT NULL,
    forename TEXT NOT NULL,
    surname TEXT NOT NULL
);

CREATE TABLE admins
(
    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_password TEXT NOT NULL,
    admin_name TEXT NOT NULL
);

CREATE TABLE customer_messages
(
    message_id integer PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    message TEXT NOT NULL,
    date DATETIME NOT NULL
);

INSERT INTO other_stock(name, quantity, description, price)
VALUES
    ('Silver Bangle',7,'A simple an elegant silver bangle with a unique design that incorporates cubic zirconia gemstones.',300),
    ('Ladies 18K White Gold Necklace With Saphire Pendant',3,'A classic design which has a beautiful saphire surrounded by diamonds in what is known as an entourage setting.', 1500),
    ('Silver Cufflinks', 20,'These cufflinks will be sure to complete any ensamble which includes a french-cuffed shirt.', 150),
    ('Gold Earrings With Diamonds', 14,'These earrings incorporate a more modern design with diamonds studding geometric gold earrings.', 800),
    ('18K White Gold With Pearl Earrings', 6, 'Classic droplet pearl earrings which are set in white gold. All of our pearls are certified fresh-water pearls', 1000),
    ('Ladies 18K White Gold Necklace With Diamond Pendand', 6, 'This necklace and pendant combination has an intentionally simplistic design which is intended to let the natural brilliance of the dimaond be the centre of attention.', 1600),
    ('Ladies Diamond Stud Earings', 4, 'Diamond stud earrings in a classic 4 prong claw setting, quiet yet dazzling.', 900),
    ('Silver Bracelet', 0 , 'A classy and unpretentious unisex silver bracelet.', 200);

INSERT INTO wedding_rings(name, price)
VALUES
    ('Broad Plain Band',  800),
    ('Broad Celtic Band',  1000),
    ('Broad Segmented Band',  900),
    ('Narrow Plain Band',  700),
    ('Narrow Band With Channel Set Diamonds', 1300),
    ('Narrow Band With Pave Set Diamonds', 1500);