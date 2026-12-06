import os
import json
import base64
import re
from pathlib import Path
from typing import Optional

import httpx

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Query,
)

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    Text,
    func,
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    Session,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATABASE_URL = "sqlite:///./fashion.db"

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "gemma3:4b"
)


# ============================================================
# DATABASE
# ============================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


# ============================================================
# PRODUCT
# ============================================================

class Product(Base):

    __tablename__ = "products"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String(200),
        nullable=False
    )

    category = Column(
        String(80),
        nullable=False
    )

    gender = Column(
        String(30),
        nullable=False
    )

    price = Column(
        Float,
        nullable=False
    )

    stock = Column(
        Integer,
        nullable=False,
        default=0
    )

    color = Column(
        String(50),
        nullable=False
    )

    sizes = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    image = Column(
        String(500),
        nullable=False
    )

    sales = Column(
        Integer,
        nullable=False,
        default=0
    )

    tags = Column(
        String(500),
        nullable=False,
        default=""
    )


# ============================================================
# ORDER
# ============================================================

class Order(Base):

    __tablename__ = "orders"

    id = Column(
        Integer,
        primary_key=True
    )

    total = Column(
        Float,
        nullable=False
    )

    items = Column(
        Text,
        nullable=False
    )

    status = Column(
        String(40),
        default="completed"
    )


# ============================================================
# REQUEST MODELS
# ============================================================

class ChatRequest(BaseModel):

    message: str


class VisionRequest(BaseModel):

    image: str
    message: str = ""


class OrderRequest(BaseModel):

    items: list[dict]
    total: float


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(
    title="AI Fashion Operations Platform",
    version="2.0.0"
)


app.mount(
    "/static",
    StaticFiles(
        directory=str(
            BASE_DIR / "static"
        )
    ),
    name="static"
)


# ============================================================
# DATABASE DEPENDENCY
# ============================================================

def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()


# ============================================================
# PRODUCT SERIALIZER
# ============================================================

def product_to_dict(
    p: Product
):

    return {

        "id": p.id,

        "name": p.name,

        "category": p.category,

        "gender": p.gender,

        "price": p.price,

        "stock": p.stock,

        "color": p.color,

        "sizes": p.sizes.split(","),

        "description": p.description,

        "image": p.image,

        "sales": p.sales,

        "tags": p.tags.split(",")
    }


# ============================================================
# SEED DATABASE
# ============================================================

def seed():

    Base.metadata.create_all(
        bind=engine
    )

    db = SessionLocal()

    try:

        if db.query(Product).count() > 0:
            return

        products = [

            Product(
                name="Dubai Linen Blazer",
                category="Blazers",
                gender="Men",
                price=249,
                stock=18,
                color="Beige",
                sizes="S,M,L,XL",
                description=(
                    "Lightweight linen blazer designed "
                    "for warm-weather smart casual looks."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1598808503746-f34c53b9323e"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=34,
                tags="formal,summer,dubai,linen"
            ),

            Product(
                name="Classic Black Dress",
                category="Dresses",
                gender="Women",
                price=189,
                stock=7,
                color="Black",
                sizes="XS,S,M,L",
                description=(
                    "Minimal black dress suitable for "
                    "dinner, events and business occasions."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1566174053879-31528523f8ae"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=51,
                tags="dress,black,party,formal"
            ),

            Product(
                name="Oversized Street Hoodie",
                category="Hoodies",
                gender="Unisex",
                price=129,
                stock=31,
                color="Grey",
                sizes="S,M,L,XL,XXL",
                description=(
                    "Soft oversized hoodie for modern "
                    "streetwear styling."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1556821840-3a63f95609a7"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=63,
                tags="streetwear,casual,hoodie"
            ),

            Product(
                name="Premium White Shirt",
                category="Shirts",
                gender="Men",
                price=99,
                stock=42,
                color="White",
                sizes="S,M,L,XL",
                description=(
                    "Clean premium cotton shirt for "
                    "office and smart casual outfits."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1602810318383-e386cc2a3ccf"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=75,
                tags="shirt,office,cotton,formal"
            ),

            Product(
                name="Satin Evening Top",
                category="Tops",
                gender="Women",
                price=119,
                stock=12,
                color="Emerald",
                sizes="XS,S,M,L",
                description=(
                    "Elegant satin top designed for "
                    "evening outfits and special occasions."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1551488831-00ddcb6c6bd3"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=28,
                tags="satin,evening,party"
            ),

            Product(
                name="Relaxed Cargo Pants",
                category="Pants",
                gender="Unisex",
                price=139,
                stock=25,
                color="Olive",
                sizes="S,M,L,XL",
                description=(
                    "Relaxed utility cargo pants "
                    "with a contemporary silhouette."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1517445312882-5c4d7d3e3a4f"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=44,
                tags="cargo,streetwear,casual"
            ),

            Product(
                name="Luxury Knit Polo",
                category="Polos",
                gender="Men",
                price=159,
                stock=4,
                color="Navy",
                sizes="M,L,XL",
                description=(
                    "Refined knit polo for "
                    "elevated casual styling."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1625910513413-5fc45d7e2f0d"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=39,
                tags="polo,knit,luxury"
            ),

            Product(
                name="Minimal Summer Skirt",
                category="Skirts",
                gender="Women",
                price=109,
                stock=16,
                color="Cream",
                sizes="XS,S,M,L",
                description=(
                    "Minimal lightweight skirt for "
                    "summer and resort styling."
                ),
                image=(
                    "https://images.unsplash.com/"
                    "photo-1583496661160-fb5886a13d27"
                    "?auto=format&fit=crop&w=900&q=80"
                ),
                sales=22,
                tags="skirt,summer,resort"
            ),
        ]

        db.add_all(products)

        db.commit()

    finally:

        db.close()


seed()


# ============================================================
# AI RESPONSE CLEANER
# ============================================================

def clean_ai_response(
    text: str
):

    if not text:
        return ""

    text = text.replace(
        "**",
        ""
    )

    text = text.replace(
        "__",
        ""
    )

    text = text.replace(
        "*",
        ""
    )

    text = text.replace(
        "_",
        ""
    )

    text = re.sub(
        r"^\s*#+\s*",
        "",
        text,
        flags=re.MULTILINE
    )

    text = re.sub(
        r"^\s*[-•]\s*",
        "",
        text,
        flags=re.MULTILINE
    )

    text = re.sub(
        r"^\s*\d+\.\s*",
        "",
        text,
        flags=re.MULTILINE
    )

    text = re.sub(
        r"\n\s*\n\s*\n+",
        "\n\n",
        text
    )

    return text.strip()


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return FileResponse(
        BASE_DIR / "static" / "index.html"
    )


# ============================================================
# ADMIN
# ============================================================

@app.get("/admin")
def admin():

    return FileResponse(
        BASE_DIR / "static" / "admin.html"
    )


# ============================================================
# PRODUCTS
# ============================================================

@app.get("/api/products")
def products(

    q: str = Query(
        "",
        max_length=100
    ),

    category: str = Query(
        "",
        max_length=80
    ),

    gender: str = Query(
        "",
        max_length=30
    ),

    max_price: Optional[float] = None,

    db: Session = Depends(get_db)
):

    rows = db.query(
        Product
    ).all()

    ql = q.lower().strip()

    result = []

    for p in rows:

        hay = (
            f"{p.name} "
            f"{p.category} "
            f"{p.gender} "
            f"{p.color} "
            f"{p.description} "
            f"{p.tags}"
        ).lower()

        if ql and ql not in hay:
            continue

        if (
            category
            and p.category.lower()
            != category.lower()
        ):
            continue

        if (
            gender
            and p.gender.lower()
            != gender.lower()
        ):
            continue

        if (
            max_price is not None
            and p.price > max_price
        ):
            continue

        result.append(
            product_to_dict(p)
        )

    return result


# ============================================================
# SINGLE PRODUCT
# ============================================================

@app.get("/api/products/{product_id}")
def product(

    product_id: int,

    db: Session = Depends(get_db)
):

    p = db.get(
        Product,
        product_id
    )

    if not p:

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product_to_dict(p)


# ============================================================
# RECOMMENDATIONS
# ============================================================

@app.get("/api/recommendations")
def recommendations(

    product_id: Optional[int] = None,

    budget: Optional[float] = None,

    occasion: str = "",

    db: Session = Depends(get_db)
):

    products = db.query(
        Product
    ).all()

    target = (
        db.get(Product, product_id)
        if product_id
        else None
    )

    words = set(
        occasion.lower().split()
    )

    scored = []

    for p in products:

        if target and p.id == target.id:
            continue

        if (
            budget is not None
            and p.price > budget
        ):
            continue

        score = p.sales * 0.15

        text = (
            f"{p.category} "
            f"{p.gender} "
            f"{p.color} "
            f"{p.tags} "
            f"{p.description}"
        ).lower()

        score += sum(
            4
            for w in words
            if w and w in text
        )

        if target:

            if (
                p.gender == target.gender
                or p.gender == "Unisex"
                or target.gender == "Unisex"
            ):
                score += 3

            if p.color == target.color:
                score += 1

        scored.append(
            (score, p)
        )

    scored.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [

        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "image": p.image,
            "description": p.description
        }

        for _, p in scored[:6]
    ]


# ============================================================
# ORDERS
# ============================================================

@app.post("/api/orders")
def create_order(

    payload: OrderRequest,

    db: Session = Depends(get_db)
):

    for item in payload.items:

        p = db.get(
            Product,
            int(item["id"])
        )

        qty = int(
            item.get(
                "quantity",
                1
            )
        )

        if not p:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Product "
                    f"{item['id']} "
                    f"not found"
                )
            )

        if p.stock < qty:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Not enough stock "
                    f"for {p.name}"
                )
            )

    for item in payload.items:

        p = db.get(
            Product,
            int(item["id"])
        )

        qty = int(
            item.get(
                "quantity",
                1
            )
        )

        p.stock -= qty

        p.sales += qty

    order = Order(

        total=payload.total,

        items=json.dumps(
            payload.items
        )
    )

    db.add(order)

    db.commit()

    return {

        "success": True,

        "order_id": order.id
    }


# ============================================================
# ADMIN STATISTICS
# ============================================================

@app.get("/api/admin/stats")
def admin_stats(

    db: Session = Depends(get_db)
):

    revenue = (
        db.query(
            func.sum(Order.total)
        ).scalar()
        or 0
    )

    orders = (
        db.query(
            func.count(Order.id)
        ).scalar()
        or 0
    )

    stock = (
        db.query(
            func.sum(Product.stock)
        ).scalar()
        or 0
    )

    top = (
        db.query(Product)
        .order_by(
            Product.sales.desc()
        )
        .limit(5)
        .all()
    )

    low = (
        db.query(Product)
        .filter(
            Product.stock <= 7
        )
        .order_by(
            Product.stock.asc()
        )
        .all()
    )

    return {

        "revenue": round(
            revenue,
            2
        ),

        "orders": orders,

        "units_in_stock": stock,

        "top_products": [

            {
                "name": p.name,
                "sales": p.sales
            }

            for p in top
        ],

        "low_stock": [

            {
                "id": p.id,
                "name": p.name,
                "stock": p.stock
            }

            for p in low
        ]
    }


# ============================================================
# TEXT AI
# ============================================================

@app.post("/api/ai/chat")
async def ai_chat(

    payload: ChatRequest,

    db: Session = Depends(get_db)
):

    catalog = db.query(
        Product
    ).all()

    catalog_text = "\n".join(

        f"{p.name} | "
        f"{p.category} | "
        f"{p.gender} | "
        f"AED {p.price} | "
        f"{p.color} | "
        f"sizes {p.sizes} | "
        f"stock {p.stock}"

        for p in catalog
    )

    system = """
You are an AI fashion assistant for a UAE fashion ecommerce store.

Be concise, friendly, natural and practical.

Recommend ONLY products from the supplied catalog.

Prices are in AED.

Never invent products, prices, sizes, colors or stock.

Help with outfits, occasions, colors, budgets and product selection.

Use plain text only.

Do not use Markdown.

Do not use asterisks.

Do not use bold.

Do not use italic formatting.

Do not use Markdown headings.

Use simple line breaks.
"""

    prompt = (
        f"{system}\n\n"
        f"CATALOG:\n{catalog_text}\n\n"
        f"CUSTOMER:\n{payload.message}\n\n"
        "Answer naturally and mention relevant "
        "product names and AED prices."
    )

    try:

        async with httpx.AsyncClient(
            timeout=60
        ) as client:

            r = await client.post(

                f"{OLLAMA_URL}/api/generate",

                json={

                    "model": OLLAMA_MODEL,

                    "prompt": prompt,

                    "stream": False
                }
            )

            r.raise_for_status()

            data = r.json()

            reply = clean_ai_response(
                data.get(
                    "response",
                    ""
                )
            )

            return {

                "reply": reply,

                "provider": "ollama",

                "model": OLLAMA_MODEL
            }

    except Exception:

        text = payload.message.lower()

        matches = []

        for p in catalog:

            hay = (
                f"{p.name} "
                f"{p.category} "
                f"{p.color} "
                f"{p.tags}"
            ).lower()

            if any(
                word in hay
                for word in text.split()
                if len(word) > 3
            ):

                matches.append(p)

        if not matches:

            matches = sorted(
                catalog,
                key=lambda p: p.sales,
                reverse=True
            )[:3]

        reply = (
            "I recommend: "
            + ", ".join(
                f"{p.name} "
                f"(AED {p.price:.0f})"
                for p in matches[:3]
            )
            + ". Tell me your occasion, "
              "budget, preferred color, "
              "or size for a more specific recommendation."
        )

        return {

            "reply": clean_ai_response(
                reply
            ),

            "provider": "fallback"
        }


# ============================================================
# VISION AI
# ============================================================

@app.post("/api/ai/vision")
async def ai_vision(

    payload: VisionRequest,

    db: Session = Depends(get_db)
):

    if not payload.image:

        raise HTTPException(
            status_code=400,
            detail="No image provided"
        )

    catalog = db.query(
        Product
    ).all()

    # --------------------------------------------------------
    # Extract Base64
    # --------------------------------------------------------

    image_data = payload.image

    if "," in image_data:

        image_data = image_data.split(
            ",",
            1
        )[1]

    try:

        base64.b64decode(
            image_data,
            validate=True
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid image data"
        )

    # --------------------------------------------------------
    # Product catalog
    # --------------------------------------------------------

    catalog_text = "\n".join(

        f"""
Product ID: {p.id}
Name: {p.name}
Category: {p.category}
Gender: {p.gender}
Price: AED {p.price}
Color: {p.color}
Sizes: {p.sizes}
Stock: {p.stock}
Description: {p.description}
Tags: {p.tags}
""".strip()

        for p in catalog
    )

    # --------------------------------------------------------
    # Vision prompt
    # --------------------------------------------------------

    system = """
You are an AI fashion vision assistant for a UAE fashion ecommerce store.

Analyze the uploaded fashion image.

Only describe visible fashion information.

Analyze:

Clothing items
Main colors
Style
Fashion aesthetic
Possible occasion
Outfit combination
Products from the supplied catalog that visually or stylistically match

Do not identify the person.

Do not guess identity.

Do not guess age.

Do not guess ethnicity.

Do not infer health.

Do not infer sensitive personal information.

Only analyze visible fashion characteristics.

Recommend ONLY products from the catalog.

Never invent products.

Never invent prices.

Never invent sizes.

Never invent stock.

Prices are AED.

Use plain text.

Do not use Markdown.

Do not use asterisks.

Do not use bold.

Do not use italic formatting.

Do not use Markdown bullet points.

Keep the response concise.
"""

    customer_request = (
        payload.message.strip()
    )

    if not customer_request:

        customer_request = (
            "Analyze this outfit and find "
            "matching products."
        )

    prompt = f"""
{system}

PRODUCT CATALOG:

{catalog_text}

CUSTOMER REQUEST:

{customer_request}

Return the analysis using this structure:

Style:
Colors:
Detected clothing:
Occasion:
Recommended products:
Outfit suggestion:
"""

    # --------------------------------------------------------
    # Ollama Vision
    # --------------------------------------------------------

    try:

        async with httpx.AsyncClient(
            timeout=120
        ) as client:

            response = await client.post(

                f"{OLLAMA_URL}/api/generate",

                json={

                    "model": OLLAMA_MODEL,

                    "prompt": prompt,

                    "images": [
                        image_data
                    ],

                    "stream": False
                }
            )

            response.raise_for_status()

            data = response.json()

            reply = clean_ai_response(
                data.get(
                    "response",
                    ""
                )
            )

            # ------------------------------------------------
            # Find catalog products mentioned by AI
            # ------------------------------------------------

            recommended_products = []

            reply_lower = reply.lower()

            for p in catalog:

                if p.name.lower() in reply_lower:

                    recommended_products.append(
                        product_to_dict(p)
                    )

            # If AI did not explicitly mention products,
            # return popular products as fallback.

            if not recommended_products:

                recommended_products = [

                    product_to_dict(p)

                    for p in sorted(
                        catalog,
                        key=lambda x: x.sales,
                        reverse=True
                    )[:4]
                ]

            return {

                "success": True,

                "reply": reply,

                "products": recommended_products[:6],

                "provider": "ollama",

                "model": OLLAMA_MODEL
            }

    except httpx.HTTPError as e:

        raise HTTPException(

            status_code=502,

            detail=(
                "Ollama vision request failed: "
                f"{str(e)}"
            )
        )

    except Exception as e:

        raise HTTPException(

            status_code=500,

            detail=(
                "Vision processing failed: "
                f"{str(e)}"
            )
        )


# ============================================================
# HEALTH
# ============================================================

@app.get("/api/health")
def health():

    return {

        "status": "ok",

        "ollama_url": OLLAMA_URL,

        "model": OLLAMA_MODEL
    }