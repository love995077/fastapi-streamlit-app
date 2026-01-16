from dotenv import load_dotenv
import os
from uuid import uuid4
from fastapi import FastAPI, Query, HTTPException, Path, status
from typing import Optional, List
from app.service.products import get_all_products, add_product, remove_product, update_product
from app.schema.product import Product,ProductUpdate
from datetime import datetime
load_dotenv(dotenv_path="app/.env")

app = FastAPI()



@app.get("/")
def greetings():
    DB_path = os.getenv("BASE_URL")
    return {'message':'hello, welocome to fastapi','DB_path':DB_path}


@app.get("/products")
def list_products(
    name: Optional[str] = Query(
        default=None,
        min_length=1,
        max_length=50,
        description="Search by product name (case insensitive)"
    ),
    sort_by_price:bool=Query(default=False,description="Sort products by price in ascending order"),
    order:str=Query(default="asc",description="Order of sorting: 'asc' for ascending, 'desc' for descending"),
    limit:int = Query(default=10,ge=1,le=100, description=" number of products returned")
    ):

    products = get_all_products()

    if name:
        needle = name.strip().lower()
        products = [
            p for p in products
            if needle in p.get("name", "").lower()
        ]

    if not products:
        raise HTTPException(status_code=404, detail="No products found matching name{name}")

    if sort_by_price:
        reverse = order.lower() == "desc"
        products.sort(key=lambda x: x.get("price", 0), reverse=reverse)
    
    total = len(products)
    products = products[0:limit]
    return {"total":total,"limit":limit,"items":products}


@app.get("/products/{product_id}")
def get_product_by_id(product_id:str=Path(...,min_length=36,max_length=38,description="The ID of the product to retrieve",examples="123e4567-e89b-12d3-a456-426614174000")):

    products = get_all_products()
    #products = [p for p in products if p["id"] == product_id]
    for product in products:
        if product["id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found")  

@app.post("/products", status_code=status.HTTP_201_CREATED, response_model=List[Product])
def create_products(products: List[Product]):
    results = []
    
    # Optional: If you want 'all or nothing', 
    # you might want to validate something here first.
    
    for product in products:
        # mode="json" ensures UUIDs and datetimes are converted to strings
        product_dict = product.model_dump(mode="json") 

        try:
            new_product = add_product(product_dict)
            results.append(new_product)
        except ValueError as e:
            # Note: If this raises, the products already added in this loop 
            # stay added in your service layer memory!
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Error adding product {product.sku}: {str(e)}"
            )

    return results


@app.delete("/products/{product_id}", status_code=status.HTTP_200_OK)
def delete_product_by_id(product_id:str=Path(...,min_length=36,max_length=38,description="The ID of the product to delete",examples="123e4567-e89b-12d3-a456-426614174000")):
    try:
        message = remove_product(product_id)
        return {"message": message}
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found")



@app.put("/products/{product_id}", status_code=status.HTTP_200_OK, response_model=Product)
def update_product_by_id(
    product_id: str = Path(
        ..., 
        min_length=36, 
        max_length=38, 
        description="The ID of the product to update",
        examples=["550e8400-e29b-41d4-a716-446655440000"]
    ),
    # Use ProductUpdate here to allow optional fields
    updated_product: ProductUpdate = None 
):
    if updated_product is None:
        raise HTTPException(status_code=400, detail="Update body cannot be empty")

    try:
        # model_dump(exclude_unset=True) is critical! 
        # It prevents overwriting existing data with 'None'
        product_dict = updated_product.model_dump(mode="json", exclude_unset=True)
        
        updated = update_product(product_id, product_dict)
        return updated
    except ValueError as e:
        # This triggers if the service can't find the ID in dummy.json
        raise HTTPException(status_code=404, detail=str(e))
