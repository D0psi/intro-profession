CREATE TABLE orders (order_id INTEGER PRIMARY KEY, user_id INTEGER, eval_set TEXT);
CREATE TABLE orders_prior (order_id INTEGER, product_id INTEGER);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    aisle TEXT,
    department TEXT,
    department_rus TEXT
);

INSERT INTO products VALUES
    (1, 'Organic Bananas', 'fresh fruits', 'produce', 'Овощи и фрукты'),
    (2, 'Strawberries', 'fresh fruits', 'produce', 'Овощи и фрукты'),
    (3, 'Greek Yogurt', 'yogurt', 'dairy eggs', 'Молочные продукты и яйца'),
    (4, 'Baby Spinach', 'packaged vegetables fruits', 'produce', 'Овощи и фрукты'),
    (5, 'Whole Milk', 'milk', 'dairy eggs', 'Молочные продукты и яйца'),
    (6, 'Rolled Oats', 'hot cereal pancake mixes', 'breakfast', 'Завтраки'),
    (7, 'Almond Butter', 'spreads', 'pantry', 'Бакалея'),
    (8, 'Blueberries', 'fresh fruits', 'produce', 'Овощи и фрукты'),
    (9, 'Whole Grain Bread', 'bread', 'bakery', 'Выпечка'),
    (10, 'Hass Avocado', 'fresh fruits', 'produce', 'Овощи и фрукты'),
    (11, 'Pasture-Raised Eggs', 'eggs', 'dairy eggs', 'Молочные продукты и яйца'),
    (12, 'Cherry Tomatoes', 'fresh vegetables', 'produce', 'Овощи и фрукты'),
    (13, 'Spaghetti', 'dry pasta', 'dry goods pasta', 'Макароны и крупы'),
    (14, 'Tomato Sauce', 'pasta sauce', 'dry goods pasta', 'Макароны и крупы'),
    (15, 'Parmesan', 'specialty cheeses', 'dairy eggs', 'Молочные продукты и яйца');

INSERT INTO orders VALUES
    (101, 1, 'prior'), (102, 1, 'prior'), (103, 1, 'prior'),
    (104, 1, 'prior'), (105, 1, 'train'),
    (201, 2, 'prior'), (202, 2, 'prior'), (301, 3, 'test');

INSERT INTO orders_prior VALUES
    (101, 1), (101, 2), (101, 3), (101, 4), (101, 6), (101, 7), (101, 10),
    (102, 1), (102, 3), (102, 5), (102, 8), (102, 9), (102, 11),
    (103, 1), (103, 2), (103, 3), (103, 4), (103, 6), (103, 8), (103, 12),
    (104, 1), (104, 2), (104, 5), (104, 9), (104, 10), (104, 11),
    (201, 13), (201, 14), (201, 15), (201, 12),
    (202, 13), (202, 14), (202, 15), (202, 4);
