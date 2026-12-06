# 👗 AI Fashion E-commerce Platform

## Overview

AI Fashion E-commerce Platform is an intelligent online fashion shopping application that combines traditional e-commerce functionality with Generative AI and Vision Language Models (VLMs).

Developed using Python and FastAPI, the platform integrates Ollama's Gemma 3 model to provide conversational fashion assistance and image-based outfit analysis.

Customers can explore fashion products, receive personalized recommendations, ask AI for styling suggestions, and upload outfit images to discover visually or stylistically matching products.

The platform also includes an administrative dashboard for monitoring sales, revenue, product inventory, and popular products.

## Key Features

### 🤖 AI Fashion Assistant
- Conversational fashion assistance powered by Ollama.
- Natural-language product discovery.
- Outfit suggestions based on occasions and budgets.
- Product recommendations using the available catalog.
- Product information grounded in catalog data.

### 👁️ Vision-Based Fashion Analysis
- Upload outfit images for AI analysis.
- Identify visible clothing items.
- Analyze outfit colors and fashion styles.
- Suggest possible occasions.
- Recommend matching products from the store catalog.
- Generate outfit combination suggestions.

### 🛍️ E-commerce Management
- Product catalog and product details.
- Search products by keywords.
- Filter by category and gender.
- Filter products by maximum price.
- Product recommendations based on budget and occasion.
- Shopping order creation.
- Inventory and sales updates.

### 📊 Admin Analytics Dashboard
- Total revenue monitoring.
- Order statistics.
- Inventory tracking.
- Top-selling product identification.
- Low-stock product monitoring.

### 🗄️ Database Management
- SQLite database integration.
- SQLAlchemy ORM.
- Product and order persistence.
- Automatic initial product catalog seeding.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Model | Gemma 3 4B |
| AI Runtime | Ollama |
| Vision AI | Vision Language Model |
| HTTP Communication | HTTPX |
| API Documentation | Swagger / OpenAPI |
| Frontend | HTML, CSS, JavaScript |

## AI Architecture

The platform integrates two AI interaction workflows:

**1. Text-Based Fashion Assistance**

Customer Query → FastAPI → Product Catalog → Ollama → Gemma 3 → Fashion Recommendations

**2. Image-Based Fashion Analysis**

Outfit Image → Base64 Encoding → FastAPI → Ollama Vision API → Gemma 3 → Outfit Analysis → Matching Catalog Products

## Backend API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Main application |
| GET | `/admin` | Admin dashboard |
| GET | `/api/products` | Retrieve and filter products |
| GET | `/api/products/{product_id}` | Retrieve individual product |
| GET | `/api/recommendations` | Product recommendations |
| POST | `/api/orders` | Create an order |
| GET | `/api/admin/stats` | Retrieve business analytics |
| POST | `/api/ai/chat` | AI fashion assistant |
| POST | `/api/ai/vision` | Image-based outfit analysis |
| GET | `/api/health` | Application health check |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Fashion-Ecommerce-Platform.git
cd AI-Fashion-Ecommerce-Platform
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn sqlalchemy httpx pydantic
```

### 4. Install Ollama and download the model

```bash
ollama pull gemma3:4b
```

### 5. Run the application

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 6. Access the application

- Main application: `http://127.0.0.1:8000`
- Admin dashboard: `http://127.0.0.1:8000/admin`
- API documentation: `http://127.0.0.1:8000/docs`

## Future Improvements

- Kubernetes deployment and container orchestration.
- PostgreSQL database integration.
- Customer authentication and authorization.
- Secure payment gateway integration.
- Advanced AI-powered visual product matching.
- Vector database integration for semantic product search.
- Personalized recommendations using customer interaction history.
- Real-time inventory synchronization.
- Scalable AI inference services.

## Project Objective

The objective of this project is to demonstrate how Generative AI and Vision Language Models can be integrated into e-commerce applications to improve product discovery, fashion assistance, visual shopping experiences, and business operations.

---

**Disclaimer:** This is a development project. Authentication, payment processing, and production-grade transaction security must be implemented before commercial deployment.
