# 电商订单系统 ER 图

```mermaid
erDiagram
    USERS {
        int id PK
        string username NN
        string email NN
        string phone
        timestamp created_at
    }

    PRODUCTS {
        int id PK
        string name NN
        string sku NN
        decimal price NN
        int stock NN
        int category_id FK
        timestamp created_at
    }

    CATEGORIES {
        int id PK
        string name NN
        string description
    }

    ORDERS {
        int id PK
        int user_id FK
        decimal total_amount NN
        string status NN
        string shipping_address NN
        timestamp created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        int product_id FK
        int quantity NN
        decimal unit_price NN
    }

    PAYMENTS {
        int id PK
        int order_id FK
        string method NN
        string status NN
        decimal amount NN
        timestamp paid_at
    }

    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in
    PRODUCTS }o--|| CATEGORIES : belongs_to
    ORDERS ||--|| PAYMENTS : has
```
