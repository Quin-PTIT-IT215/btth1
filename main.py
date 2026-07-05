from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

app = FastAPI(version="1.0")


class CarrierStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class Shift(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"


class CarrierSchema(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: CarrierStatus


class ShipmentSchema(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: str
    shift: Shift


carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


@app.get("/carriers")
def get_carriers(
    keyword: Optional[str] = None,
    status: Optional[CarrierStatus] = None,
    min_weight: Optional[int] = None
):
    result = carriers.copy()

    if keyword:
        result = [
            c for c in result
            if keyword.lower() in c["name"].lower()
            or keyword.lower() in c["code"].lower()
        ]

    if status:
        result = [
            c for c in result
            if c["status"] == status
        ]

    if min_weight:
        result = [
            c for c in result
            if c["max_weight_capacity"] >= min_weight
        ]

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=404,
        detail="Không tìm thấy đối tác vận chuyển"
    )


@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(carrier: CarrierSchema):
    for c in carriers:
        if c["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Mã đối tác vận chuyển đã tồn tại"
            )

    new_carrier = carrier.model_dump()
    new_carrier["id"] = carriers[-1]["id"] + 1 if carriers else 1

    carriers.append(new_carrier)

    return new_carrier


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: CarrierSchema):
    for index, c in enumerate(carriers):
        if c["id"] == carrier_id:

            for item in carriers:
                if item["id"] != carrier_id and item["code"].lower() == carrier.code.lower():
                    raise HTTPException(
                        status_code=400,
                        detail="Mã đối tác vận chuyển đã tồn tại"
                    )

            update_data = carrier.model_dump()
            update_data["id"] = carrier_id

            carriers[index] = update_data

            return update_data

    raise HTTPException(
        status_code=404,
        detail="Không tìm thấy đối tác vận chuyển"
    )


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carriers.remove(carrier)
            return {
                "message": "Xóa đối tác vận chuyển thành công"
            }

    raise HTTPException(
        status_code=404,
        detail="Không tìm thấy đối tác vận chuyển"
    )


@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: ShipmentSchema):
    carrier = None

    for c in carriers:
        if c["id"] == shipment.carrier_id:
            carrier = c
            break

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy đối tác vận chuyển"
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Đối tác vận chuyển không ở trạng thái hoạt động"
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Tổng khối lượng hàng hóa vượt quá khả năng vận chuyển"
        )

    new_shipment = shipment.model_dump()
    new_shipment["id"] = shipments[-1]["id"] + 1 if shipments else 1

    shipments.append(new_shipment)

    return new_shipment


@app.get("/shipments")
def get_shipments():
    return shipments