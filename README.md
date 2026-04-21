# 📚 Limkokwing Library Management API

A lightweight, asynchronous Python API simulation for managing library operations at **Limkokwing University of Creative Technology**. Supports book search, borrowing, returns, overdue fine tracking, and user history — with built-in concurrency for real-world multi-user access.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![SDG 4](https://img.shields.io/badge/SDG-4%20Quality%20Education-red)](https://sdgs.un.org/goals/goal4)

---

## ✨ Features

| Feature | Description |
|---|---|
| Book Search | Search by title, author, or category (partial match, case-insensitive) |
| Borrow Books | Issue loans with automatic 14-day due date |
| Return Books | Process returns + auto-calculate overdue fines (RM 1.50 / day) |
| Overdue Tracking | View all overdue loans, filterable by student ID |
| Borrowing History | Full loan history per user with summary stats |
| Async Concurrency | Multiple users interact simultaneously via `asyncio` |
| Type Annotations | Fully typed Python code for reliability and IDE support |
| Standard Responses | Consistent JSON envelope: `{ status, message, timestamp, data }` |

---

## 📁 Project Structure

```
limkokwing-library-api/
│
├── library_api.py        # Main API simulation (5 endpoints)
├── README.md             # Project documentation
└── .gitignore            # Git ignore rules
```

---

## 🛠️ Requirements

- **Python 3.10+** — uses union type syntax (`dict | list`) and `match` statements
- **No external libraries** — pure Python standard library only (`asyncio`, `json`, `datetime`)

---

## ▶️ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Khalidbangura/limkokwing-library-api.git
cd limkokwing-library-api

# 2. Run the simulation (no install needed)
python library_api.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Input | Output |
|--------|----------|-------|--------|
| `GET` | `/books` | `?title=` `?author=` `?category=` | List of matching books |
| `POST` | `/borrow` | `{ user_id, book_id }` | Borrowing record + due date |
| `POST` | `/return` | `{ record_id }` | Updated record + fine (if any) |
| `GET` | `/overdue` | `?user_id=` (optional) | List of overdue loans |
| `GET` | `/history` | `?user_id=` (required) | Full borrowing history + stats |

---

## 🔢 Response Format

All endpoints return a consistent JSON envelope:

```json
{
  "status": 200,
  "message": "Found 2 book(s).",
  "timestamp": "2026-04-21T10:30:00.123456",
  "data": [ ... ]
}
```

Error responses use the same shape with a non-200 status code and `"data": null`.

---

## 📖 Usage Examples

### Search for books
```python
result = await get_books(category="Computer Science")
# Returns all Computer Science books with availability info
```

### Borrow a book
```python
result = await post_borrow(user_id="STU-2024-001", book_id="B001")
# Returns borrowing record: { record_id, due_date, ... }
```

### Return a book
```python
result = await post_return(record_id="REC-STU-2024-001-B001-...")
# Returns: { status: "returned", fine_amount: 0.0, ... }
```

### Check overdue loans
```python
result = await get_overdue()                          # all users
result = await get_overdue(user_id="STU-2024-001")   # one user
```

### View borrowing history
```python
result = await get_history(user_id="STU-2024-001")
# Returns: { total_borrowed, active_loans, total_fines_rm, records }
```

---

## ⚡ Concurrency

`asyncio.gather()` fires multiple requests simultaneously. In the simulation, **5 students borrow at the same time** and **2 return simultaneously** — demonstrating that no student blocks another:

```python
results = await asyncio.gather(
    post_borrow("STU-2024-001", "B001"),
    post_borrow("STU-2024-002", "B002"),
    post_borrow("STU-2024-003", "B003"),
)
```

---

## 📚 Book Catalogue (v1.1)

| ID | Title | Author | Category |
|----|-------|--------|----------|
| B001 | Introduction to Python Programming | Mark Lutz | Computer Science |
| B002 | Data Structures and Algorithms | Thomas Cormen | Computer Science |
| B003 | The Art of Leadership | Michael Lopp | Management |
| B004 | Digital Marketing Fundamentals | Ryan Deiss | Marketing |
| B005 | Graphic Design Principles | Timothy Samara | Design |
| B006 | Artificial Intelligence: A Modern Approach | Stuart Russell | Computer Science |
| B007 | Creative Economy and Innovation | John Howkins | Business |

---

## 🌍 SDG Alignment — SDG 4: Quality Education

This project supports **UN Sustainable Development Goal 4** — ensuring inclusive and equitable quality education for all.

A digital library API removes physical and logistical barriers that disadvantage some students: equal real-time access to catalogue information, automated and fair fine calculation, and 24/7 availability regardless of library opening hours.

---

## ⚠️ Error Handling

| HTTP Code | Scenario |
|-----------|----------|
| `404` | Book or record not found |
| `409` | Book out of stock / duplicate active loan / already returned |
| `400` | Missing required input (e.g. empty `user_id`) |

---

## 🚀 Production Roadmap

To move from simulation to a production API:

1. Replace in-memory dicts with **PostgreSQL** (via `asyncpg`) or **MongoDB** (via `motor`)
2. Wrap endpoints in **FastAPI** or **Starlette** for HTTP routing
3. Add **JWT authentication** for student/staff role separation
4. Add `POST /reserve` — waitlist for unavailable books
5. Add `GET /recommendations` — personalised suggestions by faculty/history
6. Deploy on **AWS Lambda** or **Google Cloud Run** behind an API Gateway

---

## 📝 License

MIT License — free to use, modify, and distribute for educational purposes.

---

*Developed as part of a Software Engineering assignment | Limkokwing University of Creative Technology | April 2026*
