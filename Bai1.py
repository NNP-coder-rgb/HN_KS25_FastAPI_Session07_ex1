# 1. Phân tích lỗi
# 2 Test case:
# Test case 1: order_id = 999
# Kết quả hiện tại: Mặc dù không tìm thấy nhưng status_code vẫn là 200 OK và trả ra {"message": "Order not found"}
# Kết quả mong đợi: Trả về lỗi 404 và {"message": "Order not found"}
# Lỗi phát hiện: Mặc dù không tìm thấy đơn hàng nhưng vẫn trả về kết quả thành công

# Test case 2: order_id = 1
# Kết quả hiện tại: trả về status_code 200 thành công và trả về toàn bộ thông tin của đơn hàng có id = 1
# Kết quả mong muốn: Trả về status_code 200 thành công và chỉ trả về những thông tin không mang tính nhạy cảm của đơn hàng
# Lỗi phát hiện: Thông tin đơn hàng không được bảo mật, vi phạm quy chuẩn an toàn thông tin

from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel
from typing import Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

# Dữ liệu nội bộ trong bộ nhớ tạm - Chứa các trường nhạy cảm
orders_db = [
    {
        "id": 1,
        "customer_name": "Nguyen Van A",
        "total_amount": 1500000.0,
        "profit_margin": 0.25,      # Nhạy cảm - Cấm lộ!
        "supplier_id": "SUP_DELL_01" # Nhạy cảm - Cấm lộ!
    },
    {
        "id": 2,
        "customer_name": "Tran Thi B",
        "total_amount": 350000.0,
        "profit_margin": 0.30,       # Nhạy cảm - Cấm lộ!
        "supplier_id": "SUP_LOGI_02"  # Nhạy cảm - Cấm lộ!
    }
]

class OrderInternal(BaseModel):
    id: int
    customer_name: str
    total_amount: float
    profit_margin: float
    supplier_id: str

class OrderPublic(BaseModel):
    id: int
    customer_name: str
    total_amount: float

def make_response(status_code: int, message: str, data: Any = None, error:str = None, path:str = None):
    return JSONResponse(
        status_code = status_code,
        content = {
            "statusCode" : status_code,
            "message" : message,
            "data" : data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path
        }
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exception: HTTPException):
    return make_response(
        status_code=exception.status_code,
        message=exception.detail,
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exception: Exception):
    return make_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="He thong gap su co loi",
        error=str(exception),
        path=request.url.path
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    return make_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu gửi lên không hợp lệ (Validation Error)",
        error=exception.errors(),
        path=request.url.path
    )

@app.get("/orders/{order_id}", response_model= OrderPublic)
def get_order_detail(order_id: int):
    for order in orders_db:
        if order["id"] == order_id:
            return order 
        
    raise HTTPException(
        status_code= status.HTTP_404_NOT_FOUND,
        detail= "Không tìm thấy đơn hàng"
    )

