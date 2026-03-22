# QuickBite Food Delivery API 🍕

A fully functional REST API backend built with **FastAPI** as part of a 6-day internship training at Innomatics Research Labs.

## Features

- **20 REST endpoints** covering every concept from Day 1–6
- Pydantic request validation with field constraints
- CRUD operations with proper HTTP status codes (201, 404)
- Multi-step cart → checkout workflow
- Keyword search, sorting, pagination, and a combined browse endpoint

## Tech Stack

| Tool | Purpose |
|------|---------|
| FastAPI | Web framework |
| Pydantic | Request body validation |
| Uvicorn | ASGI server |

## Setup

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Open Swagger UI at: http://127.0.0.1:8000/docs

## Endpoints

### Day 1 — GET APIs
| # | Method | Route | Description |
|---|--------|-------|-------------|
| Q1 | GET | `/` | Home / welcome message |
| Q2 | GET | `/menu` | List all menu items |
| Q3 | GET | `/menu/{item_id}` | Get item by ID |
| Q4 | GET | `/menu/summary` | Counts and categories |

### Day 2 — POST + Pydantic
| # | Method | Route | Description |
|---|--------|-------|-------------|
| Q5 | POST | `/menu` | Add new menu item (201) |
| Q6 | POST | `/order` | Place a single order |

### Day 3 — Helper Functions
| # | Helper | Used in |
|---|--------|---------|
| Q7 | `find_menu_item()` | All item lookups |
| Q8 | `calculate_bill()` | Orders and cart |
| Q9 | `filter_menu_logic()` | `GET /menu/filter` |

### Day 4 — CRUD Operations
| # | Method | Route | Description |
|---|--------|-------|-------------|
| Q10 | PUT | `/menu/{item_id}` | Update price / availability |
| Q11 | DELETE | `/menu/{item_id}` | Remove menu item |
| Q12 | GET | `/order` | List all placed orders |

### Day 5 — Multi-step Workflow (Cart → Checkout)
| # | Method | Route | Description |
|---|--------|-------|-------------|
| Q13 | GET | `/cart/add` | Add item to cart |
| Q14 | GET | `/cart` | View cart + grand total |
| Q15 | DELETE | `/cart/{item_id}` | Remove item from cart |
| Q16 | POST | `/cart/checkout` | Bulk checkout → orders (201) |

### Day 6 — Advanced APIs
| # | Method | Route | Description |
|---|--------|-------|-------------|
| Q17 | GET | `/menu/search?keyword=` | Search name + category |
| Q18 | GET | `/menu/sort` | Sort by price / name / category |
| Q19 | GET | `/menu/page` | Paginated menu |
| Q20 | GET | `/menu/browse` | Combined search + sort + paginate |

## Project Structure

```
fastapi-food-delivery-app/
├── main.py
├── requirements.txt
├── README.md
└── screenshots/
    ├── Q1_home_route.png
    ├── Q2_get_all_menu.png
    └── ... (Q1–Q20)
```

## Author

Built during FastAPI Internship at **Innomatics Research Labs**.