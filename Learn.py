import asyncio
#1. Variables & Data Types
name = "Mohamed"
age = 35
is_active = True

#2. Lists & Dictionaries
users = [
    {
        "id" : 1,
        "name" : "Mohamed",
        "age" : 35,
        "is_active" : True
    },
    {
        "id" : 2,
        "name" : "Ahmed",
        "age" : 30,
        "is_active" : False
    }
]


print(users[0]['name'])

users[0]['name'] = "Mohamed Mostafa"
users.append({
    "id" : 3,
    "name" : "Omar",
    "age" : 28,
    "is_active" : True
})
print(users)

#3. List Comprehension for Filtering Active Users

#Old way to filter active users
active_users = []

for user in users:
    if user["is_active"]:
        active_users.append(user)

#New way to filter inactive users using list comprehension
inactive_users = [
    user for user in users
    if not user['is_active']
]

active_users = [
    user for user in users
    if user['is_active']
]

print(active_users)
print(inactive_users)

#4. Functions & Type Hints
#PHP:
# function calculateTotal(float $price, int $quantity): float
# {
#     return $price * $quantity;
# }

#Python:
def calculate_total(price: float, quantity: int) -> float:
    return price * quantity

print(calculate_total(10.5, 3))

#5. Mutable vs Immutable
a = [1, 2, 3]
b = a
b.append(4)
print(a) # [1, 2, 3, 4] because lists are mutable and b references the same list
print(b) # [1, 2, 3, 4] because b references the same list as a

a = 10
b = a
b = 20
print(a)  # 10
print(b)  # 20

#6 Async / Await
async def fetch_data():
    print("Fetching data...")
    await asyncio.sleep(2)
    print("Data fetched")

async def main():
    await fetch_data()

asyncio.run(main())

async def task(name: str):
    print(f"{name} started")
    await asyncio.sleep(2)
    print(f"{name} finished")

async def main():
    await asyncio.gather(
        task("Task 1"),
        task("Task 2")
    )

asyncio.run(main())