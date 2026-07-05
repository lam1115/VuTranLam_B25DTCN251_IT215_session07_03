from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0},
]
orders_db = []


class CreateOrder(BaseModel):
    product_id: int
    quantity: int


@app.post("/orders/{product_id}", status_code=status.HTTP_201_CREATED)
def order_create(order: CreateOrder):
    product = None
    for item in products_db:
        if item["id"] == order.product_id:
            product = item
            break

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy sản phẩm"
        )

    if order.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0",
        )

    if order.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho",
        )

    product["stock"] -= order.quantity

    new_order = {
        "id": 100 + len(orders_db) + 1,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total": order.quantity * product["price"],
    }

    orders_db.append(new_order)

    return {"message": "Tạo đơn hàng thành công", "order": new_order}


# 1.Phân tích bài toán (I/O):
# Input:
# API: POST /orders
# Request body:
# {
#     "product_id": 101,
#     "quantity": 2
# }

# Output:
# Trường hợp thành công: HTTP Status: 201 Created
# Trường hợp thất bại:
# Không tìm thấy: HTTP Status: 404 Not Found
# Số lượng nhỏ hơn 0 và vượt quá kho: HTTP Status: 400 Bad Request
