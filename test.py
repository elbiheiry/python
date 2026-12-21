users = [
    {"name": "Mohamed", "active": True},
    {"name": "Ahmed", "active": False},
    {"name": "Ali", "active": True}
]

active_users = [
    user for user in users 
        if user["active"]
]

print(active_users)

def calculate_order_total(
    price: float,
    quantity: int,
    discount: float
) -> float:
    total = price * quantity
    if total <= 0:
        return "Invalid total"
    return total * (1 - discount)

print(calculate_order_total(-50, 2, 0.1))