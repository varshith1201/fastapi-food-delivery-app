from fastapi import FastAPI, Query, Response, status
from pydantic import BaseModel, Field
import math

class orderRequest(BaseModel):
    customer_name : str = Field(..., min_length=2)
    item_id : int = Field(...,gt=0,)
    quentity : int = Field(...,gt=0,le=20)
    delivery_address : str = Field(..., min_length=10)
    order_type : str =Field(..., hint="delivery or pickup")

class NewMenuItem(BaseModel):
    name: str = Field(..., min_length=2)
    price: int = Field(..., gt=0)
    category: str = Field(..., min_length=2)
    is_available: bool = Field(True)

class CheckoutRequest(BaseModel):
    customer_name:    str = Field(..., min_length=2)
    delivery_address: str = Field(..., min_length=10)

def find_menu_item(item_id: int):
    for item in menu:
        if item["id"] == item_id:
            return item
    return None

def calculate_bill(item: dict, quantity: int , order_type: str):
    if order_type == "delivery":
        total = (item["price"] * quantity)+30
    else:
        total = item["price"] * quantity
    return total

def filter_menu_logic(
    category: str = None,
    max_price: int = None,
    is_available: bool = None
):
    result = menu
    if category  is not None:
        result = [i for i in result if i['category'] == category]
    if max_price is not None:
        result = [i for i in result if i['price'] <= max_price]
    if is_available is not None:
        result = [i for i in result if i['is_available'] == is_available]
    return result

app = FastAPI()

menu = [
    {"id": 1,  "name": "Margherita Pizza",    "price": 249, "category": "Pizza",   "is_available": True},
    {"id": 2,  "name": "Pepperoni Pizza",      "price": 329, "category": "Pizza",   "is_available": True},
    {"id": 3,  "name": "Classic Burger",       "price": 179, "category": "Burger",  "is_available": True},
    {"id": 4,  "name": "Cheese Burger",        "price": 199, "category": "Burger",  "is_available": False},
    {"id": 5,  "name": "Lemon Soda",           "price": 79,  "category": "Drink",   "is_available": True},
    {"id": 6,  "name": "Chocolate Brownie",    "price": 129, "category": "Dessert", "is_available": True},
    {"id": 7,  "name": "Veggie Supreme Pizza", "price": 299, "category": "Pizza",   "is_available": True},
    {"id": 8,  "name": "Farmhouse Pizza",      "price": 319, "category": "Pizza",   "is_available": True},
    {"id": 9,  "name": "Crispy Chicken Burger","price": 229, "category": "Burger",  "is_available": True},
    {"id": 10, "name": "Paneer Burger",        "price": 209, "category": "Burger",  "is_available": True},
    {"id": 11, "name": "Cold Coffee",          "price": 99,  "category": "Drink",   "is_available": True},
    {"id": 12, "name": "Vanilla Ice Cream",    "price": 119, "category": "Dessert", "is_available": True},
]

orders = []
order_counter = 1
cart = []


@app.get("/")
def read_root():
    return {"message": "Welcome to QuickBite Food Delivery"}


@app.get("/menu")
def get_menu():
    return {"items": menu, "total_count": len(menu)}


@app.get("/menu/filter")
def filter_menu(
    category: str = Query(None),
    max_price: int = Query(None),
    is_available: bool = Query(None)
):
    result = filter_menu_logic(category, max_price, is_available)
    return {"filtered_items": result, "total_count": len(result)}


@app.get("/menu/summary")
def get_menu_summary():
    total_items     = len(menu)
    available_items = sum(1 for i in menu if i["is_available"])
    categories      = sorted({i["category"] for i in menu})
    return {
        "total_menu_items":  total_items,
        "available_items":   available_items,
        "unavailable_items": total_items - available_items,
        "categories":        categories,
    }


@app.get("/menu/search")
def search_menu(keyword: str = Query(..., min_length=1)):
    keyword_lower = keyword.lower()
    results = [
        item for item in menu
        if keyword_lower in item["name"].lower()
        or keyword_lower in item["category"].lower()
    ]
    if not results:
        return {
            "message":     f"No menu items found matching '{keyword}'. Try a different keyword.",
            "total_found": 0,
            "items":       [],
        }
    return {"items": results, "total_found": len(results)}


@app.get("/menu/sort")
def sort_menu(
    sort_by: str = Query("price"),
    order:   str = Query("asc"),
):
    valid_sort_by = ["price", "name", "category"]
    valid_order   = ["asc", "desc"]

    if sort_by not in valid_sort_by:
        return {
            "error": f"Invalid sort_by '{sort_by}'. Must be one of {valid_sort_by}."
        }
    if order not in valid_order:
        return {
            "error": f"Invalid order '{order}'. Must be one of {valid_order}."
        }

    sorted_menu = sorted(menu, key=lambda i: i[sort_by], reverse=(order == "desc"))
    return {
        "sort_by":     sort_by,
        "order":       order,
        "total_count": len(sorted_menu),
        "items":       sorted_menu,
    }


@app.get("/menu/page")
def paginate_menu(
    page:  int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=10),
):
    start       = (page - 1) * limit
    page_items  = menu[start: start + limit]
    total       = len(menu)
    total_pages = math.ceil(total / limit)
    return {
        "page":        page,
        "limit":       limit,
        "total":       total,
        "total_pages": total_pages,
        "items":       page_items,
    }


@app.get("/menu/browse")
def browse_menu(
    keyword: str = Query(None),
    sort_by: str = Query("price"),
    order:   str = Query("asc"),
    page:    int = Query(1,  ge=1),
    limit:   int = Query(4,  ge=1, le=10),
):
    valid_sort_by = ["price", "name", "category"]
    valid_order   = ["asc", "desc"]

    if sort_by not in valid_sort_by:
        return {"error": f"Invalid sort_by '{sort_by}'. Must be one of {valid_sort_by}."}
    if order not in valid_order:
        return {"error": f"Invalid order '{order}'. Must be one of {valid_order}."}

    # 1. Filter
    result = menu
    if keyword:
        kw = keyword.lower()
        result = [
            i for i in result
            if kw in i["name"].lower() or kw in i["category"].lower()
        ]

    # 2. Sort
    result = sorted(result, key=lambda i: i[sort_by], reverse=(order == "desc"))

    # 3. Paginate
    total       = len(result)
    total_pages = math.ceil(total / limit) if total else 1
    start       = (page - 1) * limit
    page_items  = result[start: start + limit]

    return {
        "keyword":     keyword,
        "sort_by":     sort_by,
        "order":       order,
        "page":        page,
        "limit":       limit,
        "total":       total,
        "total_pages": total_pages,
        "items":       page_items,
    }


@app.post("/menu")
def add_menu_item(new_item: NewMenuItem, response: Response):
    existing_names = [i["name"].lower() for i in menu]
    if new_item.name.lower() in existing_names:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Menu item with this name already exists"}
    next_id = max(i["id"] for i in menu) + 1 if menu else 1
    item = {
        "id":           next_id,
        "name":         new_item.name,
        "price":        new_item.price,
        "category":     new_item.category,
        "is_available": new_item.is_available,
    }
    menu.append(item)
    response.status_code = status.HTTP_201_CREATED
    return {"message": "Menu item added successfully", "item": item}


@app.put("/menu/{item_id}")
def update_menu_item(
    item_id:      int,
    response:     Response,
    price:        int  = Query(None),
    is_available: bool = Query(None),
):
    item = find_menu_item(item_id)
    if not item:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"error": "Item not found"}
    if price        is not None: item["price"]        = price
    if is_available is not None: item["is_available"] = is_available
    return {"item": item}


@app.delete("/menu/{item_id}")
def delete_menu_item(item_id: int, response: Response):
    item = find_menu_item(item_id)
    if not item:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"error": "Item not found"}
    menu.remove(item)
    return {"message": f"Item '{item['name']}' deleted"}


@app.get("/menu/{item_id}")
def get_menu_item(item_id: int):
    item = find_menu_item(item_id)
    if not item:
        return {"error": "Item not found"}
    return {"item": item}


@app.get("/orders/search")
def search_orders(customer_name: str = Query(..., min_length=2)):
    kw = customer_name.lower()
    results = [o for o in orders if kw in o["customer_name"].lower()]
    if not results:
        return {
            "message": f"No orders found for '{customer_name}'.",
            "total_found": 0,
            "orders": [],
        }
    return {"orders": results, "total_found": len(results)}


@app.get("/orders/sort")
def sort_orders(order: str = Query("asc")):
    valid_order = ["asc", "desc"]
    if order not in valid_order:
        return {"error": f"Invalid order '{order}'. Must be one of {valid_order}."}
    sorted_orders = sorted(orders, key=lambda o: o["total_bill"], reverse=(order == "desc"))
    return {
        "order":       order,
        "total_count": len(sorted_orders),
        "orders":      sorted_orders,
    }


@app.post("/order")
def place_order(order_data: orderRequest):
    global order_counter
    item = find_menu_item(order_data.item_id)
    if not item:
        return {"error": "Item not found"}
    if not item["is_available"]:
        return {"error": "Item is currently unavailable"}
    bill  = calculate_bill(item, order_data.quentity, order_data.order_type)
    order = {
        "order_id":        order_counter,
        "customer_name":   order_data.customer_name,
        "item":            item["name"],
        "quantity":        order_data.quentity,
        "delivery_address": order_data.delivery_address,
        "order_type":      order_data.order_type,
        "total_bill":      bill,
    }
    orders.append(order)
    order_counter += 1
    return {"message": "Order placed successfully", "order": order}


@app.get("/order")
def get_orders():
    return {"orders": orders, "total_count": len(orders)}


@app.get("/cart/add")
def add_to_cart(
    item_id:  int = Query(...),
    quantity: int = Query(1),
    mode:     str = Query("pickup"),
):
    item = find_menu_item(item_id)
    if not item:
        return {"error": "Item not found"}
    if not item["is_available"]:
        return {"error": "Item is currently unavailable"}
    for cart_item in cart:
        if cart_item["item_id"] == item_id:
            cart_item["quantity"]  += quantity
            cart_item["sub_total"]  = calculate_bill(item, cart_item["quantity"], mode)
            return {"message": "Cart updated", "cart": cart}
    cart_item = {
        "item_id":    item_id,
        "item_name":  item["name"],
        "quantity":   quantity,
        "unit_price": item["price"],
        "sub_total":  calculate_bill(item, quantity, mode),
    }
    cart.append(cart_item)
    return {"message": "Item added to cart", "cart": cart_item}


@app.get("/cart")
def view_cart():
    if not cart:
        return {"message": "Cart is empty", "items": [], "grand_total": 0}
    return {
        "items":       cart,
        "item_count":  len(cart),
        "grand_total": sum(i["sub_total"] for i in cart),
    }


@app.delete("/cart/{item_id}")
def remove_from_cart(item_id: int, response: Response):
    for cart_item in cart:
        if cart_item["item_id"] == item_id:
            cart.remove(cart_item)
            return {"message": f"Item '{cart_item['item_name']}' removed from cart", "cart": cart}
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": "Item not found in cart"}


@app.post("/cart/checkout")
def checkout(checkout_data: CheckoutRequest, response: Response):
    global order_counter
    if not cart:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Cart is empty"}
    order_items = []
    grand_total = 0
    for cart_item in cart:
        order = {
            "order_id":        order_counter,
            "customer_name":   checkout_data.customer_name,
            "item":            cart_item["item_name"],
            "quantity":        cart_item["quantity"],
            "delivery_address": checkout_data.delivery_address,
            "order_type":      "delivery",
            "total_bill":      cart_item["sub_total"],
            "status":          "placed",
        }
        orders.append(order)
        order_items.append(order)
        grand_total   += cart_item["sub_total"]
        order_counter += 1
    cart.clear()
    response.status_code = status.HTTP_201_CREATED
    return {
        "message":       "Checkout successful",
        "orders_placed": order_items,
        "grand_total":   grand_total,
    }