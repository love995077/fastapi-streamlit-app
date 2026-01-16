import json
from typing import List, Dict
from pathlib import Path

# Define the path to your data file
data_file = Path(__file__).parent.parent / "data" / "products.json"

def load_products() -> List[Dict]:
    """Helper to read from JSON file."""
    if not data_file.exists() or data_file.stat().st_size == 0:
        return []
    try:
        with open(data_file, 'r', encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, ValueError):
        return []

def get_all_products() -> List[Dict]:
    """This is the function main.py is looking for."""
    return load_products()

def save_products(products: List[Dict]) -> None:
    """Helper to write to JSON file."""
    with open(data_file, 'w', encoding="utf-8") as file:
        json.dump(products, file, indent=2, ensure_ascii=False)

def add_product(product: Dict) -> Dict:
    """Adds a new product after checking for duplicates."""
    products = load_products()
    
    if any(p.get("sku") == product.get("sku") for p in products):
        raise ValueError(f"Product with SKU {product['sku']} already exists.")
        
    products.append(product)
    save_products(products)
    return product


def remove_product(id:str) -> str:
    products = get_all_products()
    for i,product in enumerate(products):
        if product["id"] == str(id):
            del products[i]
            save_products(products)
            return "Product deleted successfully."
        

def update_product(product_id: str, update_data: dict):
    products = load_products()
    
    # Check if the product exists
    product_index = next((i for i, p in enumerate(products) if p["id"] == product_id), None)
    
    if product_index is None:
        # This allows the FastAPI route to catch the error and return 404
        raise ValueError(f"Product with ID {product_id} not found")
    
    # Update the existing product
    products[product_index].update(update_data)
    save_products(products)
    return products[product_index]