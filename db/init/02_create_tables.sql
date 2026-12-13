USE olist;
GO
IF OBJECT_ID('dbo.customers','U') IS NULL
CREATE TABLE dbo.customers (
    customer_id              VARCHAR(32)   NOT NULL PRIMARY KEY,
    customer_unique_id       VARCHAR(32)   NOT NULL,
    customer_zip_code_prefix VARCHAR(5)    NULL,
    customer_city            NVARCHAR(100) NULL,
    customer_state           CHAR(2)       NULL
);
GO
IF OBJECT_ID('dbo.sellers','U') IS NULL
CREATE TABLE dbo.sellers (
    seller_id              VARCHAR(32)   NOT NULL PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(5)    NULL,
    seller_city            NVARCHAR(100) NULL,
    seller_state           CHAR(2)       NULL
);
GO
IF OBJECT_ID('dbo.products','U') IS NULL
CREATE TABLE dbo.products (
    product_id                 VARCHAR(32)   NOT NULL PRIMARY KEY,
    product_category_name      NVARCHAR(100) NULL,
    product_name_lenght        INT NULL,
    product_description_lenght INT NULL,
    product_photos_qty         INT NULL,
    product_weight_g           INT NULL,
    product_length_cm          INT NULL,
    product_height_cm          INT NULL,
    product_width_cm           INT NULL
);
GO
IF OBJECT_ID('dbo.orders','U') IS NULL
CREATE TABLE dbo.orders (
    order_id                      VARCHAR(32) NOT NULL PRIMARY KEY,
    customer_id                   VARCHAR(32) NOT NULL,
    order_status                  VARCHAR(20) NULL,
    order_purchase_timestamp      DATETIME2   NULL,
    order_approved_at             DATETIME2   NULL,
    order_delivered_carrier_date  DATETIME2   NULL,
    order_delivered_customer_date DATETIME2   NULL,
    order_estimated_delivery_date DATETIME2   NULL,
    CONSTRAINT FK_orders_customers FOREIGN KEY (customer_id) REFERENCES dbo.customers(customer_id)
);
GO
IF OBJECT_ID('dbo.order_items','U') IS NULL
CREATE TABLE dbo.order_items (
    order_id            VARCHAR(32)   NOT NULL,
    order_item_id       INT           NOT NULL,
    product_id          VARCHAR(32)   NOT NULL,
    seller_id           VARCHAR(32)   NOT NULL,
    shipping_limit_date DATETIME2     NULL,
    price               DECIMAL(10,2) NOT NULL,
    freight_value       DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_order_items PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT FK_order_items_orders   FOREIGN KEY (order_id)   REFERENCES dbo.orders(order_id),
    CONSTRAINT FK_order_items_products FOREIGN KEY (product_id) REFERENCES dbo.products(product_id),
    CONSTRAINT FK_order_items_sellers  FOREIGN KEY (seller_id)  REFERENCES dbo.sellers(seller_id)
);
GO
IF OBJECT_ID('dbo.order_payments','U') IS NULL
CREATE TABLE dbo.order_payments (
    order_id             VARCHAR(32)   NOT NULL,
    payment_sequential   INT           NOT NULL,
    payment_type         VARCHAR(20)   NULL,
    payment_installments INT           NULL,
    payment_value        DECIMAL(10,2) NULL,
    CONSTRAINT PK_order_payments PRIMARY KEY (order_id, payment_sequential),
    CONSTRAINT FK_payments_orders FOREIGN KEY (order_id) REFERENCES dbo.orders(order_id)
);
GO
IF OBJECT_ID('dbo.order_reviews','U') IS NULL
CREATE TABLE dbo.order_reviews (
    review_id               VARCHAR(32)   NOT NULL,
    order_id                VARCHAR(32)   NOT NULL,
    review_score            TINYINT       NULL,
    review_comment_title    NVARCHAR(100) NULL,
    review_comment_message  NVARCHAR(MAX) NULL,
    review_creation_date    DATETIME2     NULL,
    review_answer_timestamp DATETIME2     NULL,
    CONSTRAINT PK_order_reviews PRIMARY KEY (review_id, order_id),
    CONSTRAINT FK_reviews_orders FOREIGN KEY (order_id) REFERENCES dbo.orders(order_id)
);
GO
IF OBJECT_ID('dbo.product_category_name_translation','U') IS NULL
CREATE TABLE dbo.product_category_name_translation (
    product_category_name         NVARCHAR(100) NOT NULL PRIMARY KEY,
    product_category_name_english NVARCHAR(100) NULL
);
GO
IF OBJECT_ID('dbo.geolocation','U') IS NULL
CREATE TABLE dbo.geolocation (
    geolocation_zip_code_prefix VARCHAR(5)    NULL,
    geolocation_lat             FLOAT         NULL,
    geolocation_lng             FLOAT         NULL,
    geolocation_city            NVARCHAR(100) NULL,
    geolocation_state           CHAR(2)       NULL
);
GO
