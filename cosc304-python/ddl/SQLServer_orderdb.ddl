IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'orders')
BEGIN
  CREATE DATABASE orders;
END;
go

USE orders;
go

DROP TABLE IF EXISTS review;
DROP TABLE IF EXISTS shipment;
DROP TABLE IF EXISTS productinventory;
DROP TABLE IF EXISTS warehouse;
DROP TABLE IF EXISTS orderproduct;
DROP TABLE IF EXISTS incart;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS ordersummary;
DROP TABLE IF EXISTS paymentmethod;
DROP TABLE IF EXISTS customer;
go

CREATE TABLE customer (
    customerId          INT IDENTITY,
    firstName           VARCHAR(40),
    lastName            VARCHAR(40),
    email               VARCHAR(50) NOT NULL UNIQUE,
    phonenum            VARCHAR(20),
    address             VARCHAR(50),
    city                VARCHAR(40),
    state               VARCHAR(20),
    postalCode          VARCHAR(20),
    country             VARCHAR(40),
    userid              VARCHAR(20) NOT NULL UNIQUE,
    password            VARCHAR(30),
    role                VARCHAR(10) NOT NULL DEFAULT 'customer',
    PRIMARY KEY (customerId)
);

CREATE TABLE paymentmethod (
    paymentMethodId     INT IDENTITY,
    paymentType         VARCHAR(20),
    paymentNumber       VARCHAR(30),
    paymentExpiryDate   DATE,
    customerId          INT,
    PRIMARY KEY (paymentMethodId),
    FOREIGN KEY (customerId) REFERENCES customer(customerid)
        ON UPDATE CASCADE ON DELETE CASCADE 
);

CREATE TABLE ordersummary (
    orderId             INT IDENTITY,
    orderDate           DATETIME,
    totalAmount         DECIMAL(10,2),
    shiptoAddress       VARCHAR(50),
    shiptoCity          VARCHAR(40),
    shiptoState         VARCHAR(20),
    shiptoPostalCode    VARCHAR(20),
    shiptoCountry       VARCHAR(40),
    customerId          INT,
    PRIMARY KEY (orderId),
    FOREIGN KEY (customerId) REFERENCES customer(customerid)
        ON UPDATE CASCADE ON DELETE CASCADE 
);

CREATE TABLE category (
    categoryId          INT IDENTITY,
    categoryName        VARCHAR(50),    
    PRIMARY KEY (categoryId)
);

CREATE TABLE product (
    productId           INT IDENTITY,
    productName         VARCHAR(40),
    productPrice        DECIMAL(10,2),
    productImageURL     VARCHAR(100),
    productImage        VARBINARY(MAX),
    productDesc         VARCHAR(1000),
    categoryId          INT,
    PRIMARY KEY (productId),
    FOREIGN KEY (categoryId) REFERENCES category(categoryId)
);

CREATE TABLE orderproduct (
    orderId             INT,
    productId           INT,
    quantity            INT,
    price               DECIMAL(10,2),  
    PRIMARY KEY (orderId, productId),
    FOREIGN KEY (orderId) REFERENCES ordersummary(orderId)
        ON UPDATE CASCADE ON DELETE NO ACTION,
    FOREIGN KEY (productId) REFERENCES product(productId)
        ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE incart (
    orderId             INT,
    productId           INT,
    quantity            INT,
    price               DECIMAL(10,2),  
    PRIMARY KEY (orderId, productId),
    FOREIGN KEY (orderId) REFERENCES ordersummary(orderId)
        ON UPDATE CASCADE ON DELETE NO ACTION,
    FOREIGN KEY (productId) REFERENCES product(productId)
        ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE warehouse (
    warehouseId         INT IDENTITY,
    warehouseName       VARCHAR(30),    
    PRIMARY KEY (warehouseId)
);

CREATE TABLE shipment (
    shipmentId          INT IDENTITY,
    shipmentDate        DATETIME,   
    shipmentDesc        VARCHAR(100),   
    warehouseId         INT, 
    PRIMARY KEY (shipmentId),
    FOREIGN KEY (warehouseId) REFERENCES warehouse(warehouseId)
        ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE productinventory ( 
    productId           INT,
    warehouseId         INT,
    quantity            INT,
    price               DECIMAL(10,2),  
    PRIMARY KEY (productId, warehouseId),   
    FOREIGN KEY (productId) REFERENCES product(productId)
        ON UPDATE CASCADE ON DELETE NO ACTION,
    FOREIGN KEY (warehouseId) REFERENCES warehouse(warehouseId)
        ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE review (
    reviewId            INT IDENTITY,
    reviewRating        INT,
    reviewDate          DATETIME,   
    customerId          INT,
    productId           INT,
    reviewComment       VARCHAR(1000),          
    PRIMARY KEY (reviewId),
    FOREIGN KEY (customerId) REFERENCES customer(customerId)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (productId) REFERENCES product(productId)
        ON UPDATE CASCADE ON DELETE CASCADE
);

INSERT INTO category(categoryName) VALUES ('Audio');
INSERT INTO category(categoryName) VALUES ('Power and Cables');
INSERT INTO category(categoryName) VALUES ('Smart Home');
INSERT INTO category(categoryName) VALUES ('Wearables');
INSERT INTO category(categoryName) VALUES ('Computing');
INSERT INTO category(categoryName) VALUES ('Cameras and Photo');
INSERT INTO category(categoryName) VALUES ('Gaming');
INSERT INTO category(categoryName) VALUES ('Storage and Networking');

INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('NovaBuds Lite Earbuds', 1, 'Bluetooth 5.3, 20 hour battery with charging case', 18.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('PulseBand Wired Headset', 1, 'Wired headset with inline mic, 3.5 mm jack', 19.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('VoltLink USB-C Cable 2m', 2, 'Braided 60W charging and data cable', 10.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('ZapCharge 20W Wall Charger', 2, 'Compact USB-C fast charger, foldable plug', 22.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('ArcPower 10000mAh Power Bank', 2, 'Slim portable battery with dual USB ports', 21.35);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('FlexiDock 4-Port USB Hub', 2, 'Four USB 3.0 ports, aluminum body', 25.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('Zenith Fit Band', 4, 'Activity tracker with heart rate and sleep monitor', 30.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('MagCharge Wireless Stand', 2, '15W wireless charging stand for phones', 40.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('Lumen Mini Tablet 8-inch', 5, '8 inch display, 64 GB storage, Wi-Fi', 97.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('SnapLite Webcam 1080p', 6, 'Full HD webcam with built-in microphone', 31.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('Glimmer Smart Bulb', 3, 'Color Wi-Fi LED bulb, app and voice control', 21.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('Breeze Smart Plug 4-Pack', 3, 'Wi-Fi plugs with scheduling and energy tracking', 38.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('ClipFit Step Tracker', 4, 'Clip-on pedometer with 30 day battery', 23.25);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('SwiftCharge Car Charger', 2, 'Dual-port 30W USB car charger', 15.50);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('TurboPad Mobile Controller', 7, 'Bluetooth gamepad with phone clip', 17.45);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('KeyForge Wireless Keyboard', 5, 'Slim 2.4 GHz keyboard with number pad', 39.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('TrailView Action Camera 4K', 6, '4K waterproof action camera with mounts', 62.50);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('GripMax Thumb Grips Set', 7, '8 silicone thumb grips for controllers', 9.20);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('Vortex Wireless Gaming Headset', 7, '7.1 surround sound, detachable mic', 81.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('ClickPro Mouse Pad XL', 7, 'Extended stitched-edge desk mat, 80 x 30 cm', 10.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('DataDock 64GB Flash Drive', 8, 'USB 3.0 flash drive with metal casing', 21.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('BoomCube Mini Speaker', 1, 'Pocket Bluetooth speaker, 8 hour playtime', 14.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('StudioLite Wired Headphones', 1, 'Over-ear stereo headphones, foldable', 18.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('PocketPod Phone Tripod', 6, 'Flexible tabletop tripod with phone grip', 19.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('LensGuard Clip-On Lens Kit', 6, 'Wide-angle and macro clip lenses for phones', 18.40);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('ShutterPal Bluetooth Remote', 6, 'Wireless camera shutter remote', 9.65);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('LinkPlus Ethernet Adapter', 8, 'USB-C to gigabit Ethernet adapter', 14.00);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('BraidTech USB-C Cable 3-Pack', 2, 'Three 1m braided charging cables', 21.05);
INSERT product(productName, categoryId, productDesc, productPrice) VALUES ('TuneTag Bluetooth Receiver', 1, 'Adds Bluetooth to any 3.5 mm audio system', 14.00);

INSERT INTO warehouse(warehouseName) VALUES ('Main warehouse');
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (1, 1, 5, 18);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (2, 1, 10, 19);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (3, 1, 3, 10);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (4, 1, 2, 22);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (5, 1, 6, 21.35);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (6, 1, 3, 25);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (7, 1, 1, 30);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (8, 1, 0, 40);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (9, 1, 2, 97);
INSERT INTO productInventory(productId, warehouseId, quantity, price) VALUES (10, 1, 3, 31);

INSERT INTO customer (firstName, lastName, email, phonenum, address, city, state, postalCode, country, userid, password, role) VALUES ('Arnold', 'Anderson', 'a.anderson@gmail.com', '204-111-2222', '103 AnyWhere Street', 'Winnipeg', 'MB', 'R3X 45T', 'Canada', 'arnold' , '304Arnold!', 'admin');
INSERT INTO customer (firstName, lastName, email, phonenum, address, city, state, postalCode, country, userid, password) VALUES ('Bobby', 'Brown', 'bobby.brown@hotmail.ca', '572-342-8911', '222 Bush Avenue', 'Boston', 'MA', '22222', 'United States', 'bobby' , '304Bobby!');
INSERT INTO customer (firstName, lastName, email, phonenum, address, city, state, postalCode, country, userid, password) VALUES ('Candace', 'Cole', 'cole@charity.org', '333-444-5555', '333 Central Crescent', 'Chicago', 'IL', '33333', 'United States', 'candace' , '304Candace!');
INSERT INTO customer (firstName, lastName, email, phonenum, address, city, state, postalCode, country, userid, password) VALUES ('Darren', 'Doe', 'oe@doe.com', '250-807-2222', '444 Dover Lane', 'Kelowna', 'BC', 'V1V 2X9', 'Canada', 'darren' , '304Darren!');
INSERT INTO customer (firstName, lastName, email, phonenum, address, city, state, postalCode, country, userid, password) VALUES ('Elizabeth', 'Elliott', 'engel@uiowa.edu', '555-666-7777', '555 Everwood Street', 'Iowa City', 'IA', '52241', 'United States', 'beth' , '304Beth!');
-- Order 1 can be shipped as have enough inventory
DECLARE @orderId int
INSERT INTO ordersummary (customerId, orderDate, totalAmount) VALUES (1, '2026-10-15 10:25:55', 91.70)
SELECT @orderId = @@IDENTITY
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 1, 1, 18)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 5, 2, 21.35)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 10, 1, 31);

INSERT INTO ordersummary (customerId, orderDate, totalAmount) VALUES (2, '2026-10-16 18:00:00', 106.75)
SELECT @orderId = @@IDENTITY
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 5, 5, 21.35);

-- Order 3 cannot be shipped as do not have enough inventory for item 7
INSERT INTO ordersummary (customerId, orderDate, totalAmount) VALUES (3, '2026-10-15 3:30:22', 140)
SELECT @orderId = @@IDENTITY
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 6, 2, 25)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 7, 3, 30);

INSERT INTO ordersummary (customerId, orderDate, totalAmount) VALUES (2, '2026-10-17 05:45:11', 327.85)
SELECT @orderId = @@IDENTITY
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 3, 4, 10)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 8, 3, 40)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 13, 3, 23.25)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 28, 2, 21.05)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 29, 4, 14);

INSERT INTO ordersummary (customerId, orderDate, totalAmount) VALUES (5, '2026-10-15 10:25:55', 277.40)
SELECT @orderId = @@IDENTITY
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 5, 4, 21.35)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 19, 2, 81)
INSERT INTO orderproduct (orderId, productId, quantity, price) VALUES (@orderId, 20, 3, 10);

-- New SQL DDL for lab 8
UPDATE Product SET productImageURL = 'img/img1.jpg' WHERE ProductId = 1;
UPDATE Product SET productImageURL = 'img/2.jpg' WHERE ProductId = 2;
UPDATE Product SET productImageURL = 'img/3.jpg' WHERE ProductId = 3;
UPDATE Product SET productImageURL = 'img/4.jpg' WHERE ProductId = 4;
UPDATE Product SET productImageURL = 'img/5.jpg' WHERE ProductId = 5;

