# 📚 Limkokwing Library Management API

A lightweight, asynchronous Python API simulation for managing library operations at Limkokwing University. Supports book search, borrowing, returns, and overdue fine tracking — with built-in concurrency for multi-user access.

---

## 🚀 Features

- **Book Search** — Search by title, author, or category (partial match, case-insensitive)
- **Borrow Books** — Issue loans with automatic 14-day due date assignment
- **Return Books** — Process returns and auto-calculate overdue fines (RM 1.50/day)
- **Overdue Tracking** — View all overdue loans, filterable by student ID
- **Async Concurrency** — Multiple users can interact with the system simultaneously using `asyncio`
- **Type Annotations** — Fully typed Python code for reliability and IDE support

---

## 📁 Project Structure

```
limkokwing-library-api/
│
├── library_api.py        # Main API simulation (4 endpoints)
├── README.md             # Project documentation
└── .gitignore            # Git ignore rules
```

---

## 🛠️ Requirements

- Python 3.10 or higher (for union type syntax and match statements)
- No external libraries needed — uses only Python standard library

---

## ▶️ How to Run

```bash
# Clone the repository
git clone https://github.com/<your-username>/limkokwing-library-api.git
cd limkokwing-library-api

# Run the simulation
python library_api.py
```

---

## 📡 API Endpoints

| Method | Endpoint   | Description                             |
|--------|------------|-----------------------------------------|
| GET    | `/books`   | Search books by title, author, category |
| POST   | `/borrow`  | Borrow a book (requires user + book ID) |
| POST   | `/return`  | Return a book by borrowing record ID    |
| GET    | `/overdue` | List all overdue loans (with fines)     |

---

## 📖 Example Usage

### Search for books
```python
result = await get_books(category="Computer Science")
# Returns list of matching books with availability
```

### Borrow a book
```python
result = await post_borrow(user_id="STU-2024-001", book_id="B001")
# Returns borrowing record with due date
```

### Return a book
```python
result = await post_return(record_id="REC-STU-2024-001-B001-20260417120000")
# Returns updated record + overdue fine if applicable
```

### Check overdue books
```python
result = await get_overdue(user_id="STU-2024-001")
# Returns list of overdue borrowing records
```

---

## ⚡ Concurrency Demo

The simulation in `library_api.py` demonstrates how multiple users borrow and return books simultaneously using `asyncio.gather()`. This models real-world library concurrency without any request blocking.

---

## 📌 SDG Alignment

This project supports **SDG 4 — Quality Education** by providing equal and efficient access to knowledge resources for all Limkokwing students and staff.

---

## 📝 License

MIT License — free to use and modify for educational purposes.

---

*Developed as part of a software engineering assignment | Limkokwing University of Creative Technology*
