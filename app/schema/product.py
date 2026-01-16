from pydantic import BaseModel, Field, EmailStr, AnyUrl, field_validator, model_validator, computed_field
from typing import Annotated, Literal, Optional
from uuid import UUID
from datetime import datetime


class Dimensions(BaseModel):
    length: Annotated[
        float,
        Field(gt=0, title="Length of the product in cm", json_schema_extra={"example": 15.5})
    ]
    width: Annotated[
        float,
        Field(gt=0, title="Width of the product in cm", json_schema_extra={"example": 10.0})
    ]
    height: Annotated[
        float,
        Field(gt=0, title="Height of the product in cm", json_schema_extra={"example": 5.0})
    ]


class Seller(BaseModel):
    seller_id: UUID
    name: Annotated[
        str,
        Field(
            min_length=2,
            max_length=50,
            title="Seller Name",
            description="Name of the seller",
            json_schema_extra={"example": "TechStore"}
        )
    ]
    email: EmailStr
    website: AnyUrl

    @field_validator("email", mode="after")
    @classmethod
    def validate_seller_email(cls, value: EmailStr):
        allowed_domains = ["mistore.in", "hpworld.in"]
        domain = str(value).split("@")[-1].lower()

        if domain not in allowed_domains:
            raise ValueError(
                f"Email domain '{domain}' is not allowed. "
                f"Allowed domains are: {', '.join(allowed_domains)}"
            )
        return value


class Product(BaseModel):
    id: UUID

    sku: Annotated[
        str,
        Field(
            min_length=6,
            max_length=36,
            title="SKU",
            description="Stock Keeping Unit",
            examples=["SKU-12345-355"]
        )
    ]

    name: Annotated[
        str,
        Field(
            min_length=2,
            max_length=60,
            title="Product Name",
            description="Name of the product",
            examples=["Wireless Mouse"]
        )
    ]

    description: Annotated[
        Optional[str],
        Field(default=None, title="Product Description")
    ]

    category: Annotated[
        str,
        Field(min_length=2, max_length=30, title="Product Category")
    ]

    brand: Annotated[
        Optional[str],
        Field(default=None, min_length=2, max_length=80, title="Product Brand")
    ]

    price: Annotated[float, Field(gt=0, title="Product Price")]

    currency: Literal["INR"] = "INR"

    discount_percent: Annotated[
        float,
        Field(default=0, ge=0, le=100, description="Discount percentage (0–100%)")
    ]

    stock: Annotated[int, Field(ge=0, title="Stock Quantity")]

    is_active: bool = True

    rating: Annotated[
        Optional[float],
        Field(default=None, ge=0, le=5)
    ]

    tags: Annotated[
        Optional[list[str]],
        Field(default=None, title="Product Tags")
    ]

    image_urls: Annotated[
        list[AnyUrl],
        Field(
            title="Image URLs",
            json_schema_extra={
                "example": [
                    "https://example.com/images/product1.jpg",
                    "https://example.com/images/product2.jpg"
                ]
            }
        )
    ]

    dimensions_cm: Optional[Dimensions]
    seller: Seller
    created_at: datetime

    # SKU VALIDATOR
    @field_validator("sku", mode="after")
    @classmethod
    def validate_sku_format(cls, sku_value: str):
        if "-" not in sku_value:
            raise ValueError("SKU must contain a hyphen ('-').")

        last = sku_value.split("-")[-1]
        if not (len(last) == 3 and last.isdigit()):
            raise ValueError("The last part of the SKU must be exactly three digits.")

        return sku_value

    # BUSINESS RULES
    @model_validator(mode="after")
    def check_business_rules(self):
        if self.stock == 0 and self.is_active:
            raise ValueError("If stock is 0, is_active must be False.")
        
        if self.discount_percent > 0 and (self.rating is None or self.rating == 0):
            raise ValueError("If discount_percent > 0, rating must be greater than 0.")
        return self

    # COMPUTED FIELDS
    @computed_field
    @property
    def final_price(self) -> float:
        return round(self.price * (1 - self.discount_percent / 100), 2)

    @computed_field
    @property
    def volume(self) -> Optional[float]:
        if self.dimensions_cm is None:
            return None
        d = self.dimensions_cm
        return round(d.length * d.width * d.height, 2)



# update pydantic ------------------------------------------------------------------------------------------------- 

# Update schema for Dimensions
class DimensionsUpdate(BaseModel):
    length: Optional[float] = Field(None, gt=0)
    width: Optional[float] = Field(None, gt=0)
    height: Optional[float] = Field(None, gt=0)

# Update schema for Seller
class SellerUpdate(BaseModel):
    seller_id: Optional[UUID] = None
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    website: Optional[AnyUrl] = None

# Main Update schema for Product
class ProductUpdate(BaseModel):
    id: Optional[UUID] = None
    sku: Optional[str] = Field(None, min_length=6, max_length=36)
    name: Optional[str] = Field(None, min_length=2, max_length=60)
    description: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    discount_percent: Optional[float] = Field(None, ge=0, le=100)
    stock: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    tags: Optional[list[str]] = None
    image_urls: Optional[list[AnyUrl]] = None
    
    # Use the nested update schemas here
    dimensions_cm: Optional[DimensionsUpdate] = None
    seller: Optional[SellerUpdate] = None