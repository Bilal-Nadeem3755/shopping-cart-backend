from fastapi import APIRouter, Depends, HTTPException
from app.db.mongodb import users_collection
from app.utils.jwt import verify_token
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/cart", tags=["Cart"])


# ========= SCHEMAS =========
class CartItem(BaseModel):
    item_id: str
    quantity: int = 1


class CartUpdateItem(BaseModel):
    item_id: str
    quantity: int  # +ve = add, -ve = remove


class CartUpdateRequest(BaseModel):
    items: List[CartUpdateItem]


# ========= ADD TO CART (SINGLE ITEM) =========
@router.post("/add")
def add_to_cart(
    item: CartItem,
    user_email: str = Depends(verify_token)
):
    user = users_collection.find_one({"email": user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    cart = user.get("cart", {})

    cart[item.item_id] = cart.get(item.item_id, 0) + item.quantity

    users_collection.update_one(
        {"email": user_email},
        {"$set": {"cart": cart}}
    )

    return {"message": "Item added to cart", "cart": cart}


# ========= REMOVE FROM CART (SINGLE ITEM) =========
@router.post("/remove")
def remove_from_cart(
    item: CartItem,
    user_email: str = Depends(verify_token)
):
    user = users_collection.find_one({"email": user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    cart = user.get("cart", {})

    if item.item_id not in cart:
        raise HTTPException(status_code=400, detail="Item not in cart")

    cart[item.item_id] -= item.quantity

    if cart[item.item_id] <= 0:
        del cart[item.item_id]

    users_collection.update_one(
        {"email": user_email},
        {"$set": {"cart": cart}}
    )

    return {"message": "Item removed", "cart": cart}


# ========= BULK UPDATE CART (MULTIPLE ITEMS) =========
@router.put("/update")
def update_cart(
    data: CartUpdateRequest,
    user_email: str = Depends(verify_token)
):
    user = users_collection.find_one({"email": user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    cart = user.get("cart", {})

    for item in data.items:
        current_qty = cart.get(item.item_id, 0)
        new_qty = current_qty + item.quantity

        if new_qty > 0:
            cart[item.item_id] = new_qty
        else:
            cart.pop(item.item_id, None)

    users_collection.update_one(
        {"email": user_email},
        {"$set": {"cart": cart}}
    )

    return {
        "message": "Cart updated successfully",
        "cart": cart
    }


# ========= VIEW CART =========
@router.get("")
def view_cart(user_email: str = Depends(verify_token)):
    user = users_collection.find_one(
        {"email": user_email},
        {"_id": 0, "cart": 1}
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"cart": user.get("cart", {})}

# ========= CLEAR CART =========
@router.delete("/clear")
def clear_cart(user_email: str = Depends(verify_token)):
    user = users_collection.find_one({"email": user_email})

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    users_collection.update_one(
        {"email": user_email},
        {"$set": {"cart": {}}}
    )

    return {
        "message": "Cart cleared successfully",
        "cart": {}
    }

