"""
Limkokwing Library Management API
Simulates async REST endpoints for book search, borrowing, returns, and overdue tracking.
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional

# ─────────────────────────────────────────────
# In-memory "database" (simulates a real DB)
# ─────────────────────────────────────────────

BOOKS: dict[str, dict] = {
    "B001": {
        "id": "B001",
        "title": "Introduction to Python Programming",
        "author": "Mark Lutz",
        "category": "Computer Science",
        "available": True,
        "total_copies": 3,
        "available_copies": 3,
    },
    "B002": {
        "id": "B002",
        "title": "Data Structures and Algorithms",
        "author": "Thomas Cormen",
        "category": "Computer Science",
        "available": True,
        "total_copies": 2,
        "available_copies": 2,
    },
    "B003": {
        "id": "B003",
        "title": "The Art of Leadership",
        "author": "Michael Lopp",
        "category": "Management",
        "available": True,
        "total_copies": 1,
        "available_copies": 1,
    },
    "B004": {
        "id": "B004",
        "title": "Digital Marketing Fundamentals",
        "author": "Ryan Deiss",
        "category": "Marketing",
        "available": True,
        "total_copies": 4,
        "available_copies": 4,
    },
    "B005": {
        "id": "B005",
        "title": "Graphic Design Principles",
        "author": "Timothy Samara",
        "category": "Design",
        "available": True,
        "total_copies": 2,
        "available_copies": 2,
    },
}

BORROWING_RECORDS: dict[str, dict] = {}  # record_id -> record
FINE_PER_DAY: float = 1.50  # RM 1.50 per overdue day
LOAN_PERIOD_DAYS: int = 14


# ─────────────────────────────────────────────
# Utility Helpers
# ─────────────────────────────────────────────

def success_response(data: dict | list, message: str = "OK") -> dict:
    return {"status": 200, "message": message, "data": data}

def error_response(code: int, message: str) -> dict:
    return {"status": code, "message": message, "data": None}

def generate_record_id(user_id: str, book_id: str) -> str:
    return f"REC-{user_id}-{book_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"


# ─────────────────────────────────────────────
# ENDPOINT 1: GET /books  — Search for books
# ─────────────────────────────────────────────

async def get_books(
    title: Optional[str] = None,
    author: Optional[str] = None,
    category: Optional[str] = None,
) -> dict:
    """
    Search the library catalogue by title, author, or category.
    All filters are case-insensitive and support partial matching.

    Input:
        title    (str, optional) – e.g. "Python"
        author   (str, optional) – e.g. "Cormen"
        category (str, optional) – e.g. "Computer Science"

    Output:
        List of matching book objects with availability info.
    """
    await asyncio.sleep(0.05)          # simulate network/DB latency

    results: list[dict] = []
    for book in BOOKS.values():
        if title and title.lower() not in book["title"].lower():
            continue
        if author and author.lower() not in book["author"].lower():
            continue
        if category and category.lower() not in book["category"].lower():
            continue
        results.append(book)

    if not results:
        return error_response(404, "No books found matching your search criteria.")

    return success_response(results, f"Found {len(results)} book(s).")


# ─────────────────────────────────────────────
# ENDPOINT 2: POST /borrow  — Borrow a book
# ─────────────────────────────────────────────

async def post_borrow(user_id: str, book_id: str) -> dict:
    """
    Borrow a book on behalf of a registered user.

    Input:
        user_id (str) – e.g. "STU-2024-001"
        book_id (str) – e.g. "B001"

    Output:
        Borrowing record with due date, or error if unavailable.
    """
    await asyncio.sleep(0.08)          # simulate DB write latency

    # Validate book exists
    if book_id not in BOOKS:
        return error_response(404, f"Book '{book_id}' not found in the catalogue.")

    book = BOOKS[book_id]

    # Check availability
    if book["available_copies"] < 1:
        return error_response(409, f"Sorry, '{book['title']}' is currently out of stock.")

    # Check user hasn't already borrowed the same book
    for rec in BORROWING_RECORDS.values():
        if rec["user_id"] == user_id and rec["book_id"] == book_id and rec["status"] == "borrowed":
            return error_response(409, "You already have an active loan for this book.")

    # Create borrowing record
    borrow_date = datetime.now()
    due_date = borrow_date + timedelta(days=LOAN_PERIOD_DAYS)
    record_id = generate_record_id(user_id, book_id)

    BORROWING_RECORDS[record_id] = {
        "record_id": record_id,
        "user_id": user_id,
        "book_id": book_id,
        "book_title": book["title"],
        "borrow_date": borrow_date.isoformat(),
        "due_date": due_date.isoformat(),
        "return_date": None,
        "status": "borrowed",
        "fine_amount": 0.0,
    }

    # Update stock
    BOOKS[book_id]["available_copies"] -= 1
    if BOOKS[book_id]["available_copies"] == 0:
        BOOKS[book_id]["available"] = False

    return success_response(
        BORROWING_RECORDS[record_id],
        f"Book borrowed successfully. Due date: {due_date.strftime('%d %b %Y')}.",
    )


# ─────────────────────────────────────────────
# ENDPOINT 3: POST /return  — Return a book
# ─────────────────────────────────────────────

async def post_return(record_id: str) -> dict:
    """
    Return a borrowed book. Calculates any overdue fine automatically.

    Input:
        record_id (str) – e.g. "REC-STU-2024-001-B001-20250101120000"

    Output:
        Updated record with return date and any applicable fine, or error.
    """
    await asyncio.sleep(0.07)

    # Validate record
    if record_id not in BORROWING_RECORDS:
        return error_response(404, f"Borrowing record '{record_id}' not found.")

    record = BORROWING_RECORDS[record_id]

    if record["status"] == "returned":
        return error_response(409, "This book has already been returned.")

    return_date = datetime.now()
    due_date = datetime.fromisoformat(record["due_date"])

    # Calculate fine
    fine = 0.0
    days_overdue = (return_date - due_date).days
    if days_overdue > 0:
        fine = round(days_overdue * FINE_PER_DAY, 2)

    # Update record
    record["return_date"] = return_date.isoformat()
    record["status"] = "returned"
    record["fine_amount"] = fine
    record["days_overdue"] = max(0, days_overdue)

    # Restock book
    book_id = record["book_id"]
    BOOKS[book_id]["available_copies"] += 1
    BOOKS[book_id]["available"] = True

    msg = "Book returned successfully."
    if fine > 0:
        msg += f" Overdue fine: RM {fine:.2f} ({days_overdue} day(s))."

    return success_response(record, msg)


# ─────────────────────────────────────────────
# ENDPOINT 4: GET /overdue  — Track overdue books
# ─────────────────────────────────────────────

async def get_overdue(user_id: Optional[str] = None) -> dict:
    """
    Retrieve all currently overdue borrowing records.
    Staff can view all; optionally filter by a specific student/user ID.

    Input:
        user_id (str, optional) – filter to a specific user

    Output:
        List of overdue records with fine amounts calculated.
    """
    await asyncio.sleep(0.06)

    now = datetime.now()
    overdue_list: list[dict] = []

    for record in BORROWING_RECORDS.values():
        if record["status"] != "borrowed":
            continue

        due_date = datetime.fromisoformat(record["due_date"])
        days_overdue = (now - due_date).days

        if days_overdue > 0:
            if user_id and record["user_id"] != user_id:
                continue

            fine = round(days_overdue * FINE_PER_DAY, 2)
            overdue_list.append({
                **record,
                "days_overdue": days_overdue,
                "fine_amount": fine,
            })

    if not overdue_list:
        return success_response([], "No overdue records found.")

    return success_response(overdue_list, f"{len(overdue_list)} overdue record(s) found.")


# ─────────────────────────────────────────────
# CONCURRENT SIMULATION — multiple users borrow
# ─────────────────────────────────────────────

async def simulate_concurrent_borrowing() -> None:
    """
    Simulates three students attempting to borrow books simultaneously,
    demonstrating async concurrency — no student waits for another to finish.
    """
    print("\n" + "=" * 60)
    print("  LIMKOKWING LIBRARY API — CONCURRENT SIMULATION")
    print("=" * 60)

    # ── Search Demo ──────────────────────────────────────────
    print("\n📚  [GET /books?category=Computer+Science]")
    result = await get_books(category="Computer Science")
    print(json.dumps(result, indent=2))

    # ── Concurrent Borrow Requests ───────────────────────────
    print("\n⚡  [POST /borrow] — Three students borrowing at the same time...")
    borrow_tasks = [
        post_borrow("STU-2024-001", "B001"),   # Aigerim borrows Python book
        post_borrow("STU-2024-002", "B002"),   # Darren borrows Algorithms book
        post_borrow("STU-2024-003", "B003"),   # Fatima borrows Leadership book
    ]
    borrow_results = await asyncio.gather(*borrow_tasks)

    record_ids: list[str] = []
    for i, res in enumerate(borrow_results, 1):
        print(f"\n  Student {i} borrow response:")
        print(json.dumps(res, indent=4))
        if res["status"] == 200:
            record_ids.append(res["data"]["record_id"])

    # ── Concurrent Return Requests ───────────────────────────
    if record_ids:
        print("\n🔄  [POST /return] — Two students returning books simultaneously...")
        return_tasks = [post_return(rid) for rid in record_ids[:2]]
        return_results = await asyncio.gather(*return_tasks)

        for i, res in enumerate(return_results, 1):
            print(f"\n  Student {i} return response:")
            print(json.dumps(res, indent=4))

    # ── Overdue Check ─────────────────────────────────────────
    print("\n🚨  [GET /overdue] — Checking for overdue books...")
    overdue_result = await get_overdue()
    print(json.dumps(overdue_result, indent=2))

    # ── Error Handling Demo ───────────────────────────────────
    print("\n❌  [POST /borrow] — Attempting to borrow a non-existent book...")
    err_result = await post_borrow("STU-2024-001", "B999")
    print(json.dumps(err_result, indent=2))

    print("\n" + "=" * 60)
    print("  SIMULATION COMPLETE")
    print("=" * 60 + "\n")


# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────

if __name__ == "__main__":
    asyncio.run(simulate_concurrent_borrowing())
