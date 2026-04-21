"""
=============================================================
  Limkokwing Library Management API
  ===================================
  Version   : 1.1.0
  Author    : Khalidbangura
  GitHub    : github.com/Khalidbangura/limkokwing-library-api
  Language  : Python 3.10+
  License   : MIT

  Simulates async REST endpoints for:
    - Book search  (title, author, category)
    - Borrowing & returning books
    - Overdue fine tracking
    - User borrowing history
    - Concurrent multi-user access via asyncio

  Endpoints:
    GET  /books        - Search the catalogue
    POST /borrow       - Issue a 14-day book loan
    POST /return       - Return a book + auto fine calc
    GET  /overdue      - List all overdue loans
    GET  /history      - View a user's borrowing history

  Fine Rate  : RM 1.50 per overdue day
  Loan Period: 14 days
=============================================================
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional


# ---------------------------------------------------------
# In-memory "database"
# Replace with asyncpg / motor in production
# ---------------------------------------------------------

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
    "B006": {
        "id": "B006",
        "title": "Artificial Intelligence: A Modern Approach",
        "author": "Stuart Russell",
        "category": "Computer Science",
        "available": True,
        "total_copies": 3,
        "available_copies": 3,
    },
    "B007": {
        "id": "B007",
        "title": "Creative Economy and Innovation",
        "author": "John Howkins",
        "category": "Business",
        "available": True,
        "total_copies": 2,
        "available_copies": 2,
    },
}

BORROWING_RECORDS: dict[str, dict] = {}    # record_id -> record
FINE_PER_DAY: float = 1.50                 # RM 1.50 per overdue day
LOAN_PERIOD_DAYS: int = 14


# ---------------------------------------------------------
# Utility Helpers
# ---------------------------------------------------------

def success_response(data: dict | list, message: str = "OK") -> dict:
    return {
        "status": 200,
        "message": message,
        "timestamp": datetime.now().isoformat(),
        "data": data,
    }


def error_response(code: int, message: str) -> dict:
    return {
        "status": code,
        "message": message,
        "timestamp": datetime.now().isoformat(),
        "data": None,
    }


def generate_record_id(user_id: str, book_id: str) -> str:
    ts = datetime.now().strftime("%Y%m%d%H%M%S%f")[:18]
    return f"REC-{user_id}-{book_id}-{ts}"


# ---------------------------------------------------------
# ENDPOINT 1: GET /books  -- Search the catalogue
# ---------------------------------------------------------

async def get_books(
    title: Optional[str] = None,
    author: Optional[str] = None,
    category: Optional[str] = None,
) -> dict:
    """
    Search the library catalogue by title, author, or category.
    All filters are case-insensitive and support partial matching.
    Multiple filters can be combined (AND logic).

    Args:
        title    : Partial book title  (e.g. "Python")
        author   : Partial author name (e.g. "Cormen")
        category : Category name       (e.g. "Computer Science")

    Returns:
        JSON envelope with a list of matching book objects.
    """
    await asyncio.sleep(0.05)

    results: list[dict] = []
    for book in BOOKS.values():
        if title    and title.lower()    not in book["title"].lower():
            continue
        if author   and author.lower()   not in book["author"].lower():
            continue
        if category and category.lower() not in book["category"].lower():
            continue
        results.append(book)

    if not results:
        return error_response(404, "No books found matching your search criteria.")

    return success_response(results, f"Found {len(results)} book(s).")


# ---------------------------------------------------------
# ENDPOINT 2: POST /borrow  -- Borrow a book
# ---------------------------------------------------------

async def post_borrow(user_id: str, book_id: str) -> dict:
    """
    Issue a 14-day book loan to a registered user.

    Business rules:
      - Book must exist in the catalogue
      - At least one copy must be available
      - User must not already hold an active loan for the same book

    Args:
        user_id : Student/staff ID (e.g. "STU-2024-001")
        book_id : Book catalogue ID (e.g. "B001")

    Returns:
        Borrowing record with record_id, borrow_date, due_date.
    """
    await asyncio.sleep(0.08)

    if book_id not in BOOKS:
        return error_response(404, f"Book '{book_id}' not found in the catalogue.")

    book = BOOKS[book_id]

    if book["available_copies"] < 1:
        return error_response(409, f"'{book['title']}' is currently out of stock.")

    for rec in BORROWING_RECORDS.values():
        if (
            rec["user_id"]  == user_id
            and rec["book_id"] == book_id
            and rec["status"]  == "borrowed"
        ):
            return error_response(409, "You already have an active loan for this book.")

    borrow_date = datetime.now()
    due_date    = borrow_date + timedelta(days=LOAN_PERIOD_DAYS)
    record_id   = generate_record_id(user_id, book_id)

    BORROWING_RECORDS[record_id] = {
        "record_id"   : record_id,
        "user_id"     : user_id,
        "book_id"     : book_id,
        "book_title"  : book["title"],
        "borrow_date" : borrow_date.isoformat(),
        "due_date"    : due_date.isoformat(),
        "return_date" : None,
        "status"      : "borrowed",
        "fine_amount" : 0.0,
        "days_overdue": 0,
    }

    BOOKS[book_id]["available_copies"] -= 1
    if BOOKS[book_id]["available_copies"] == 0:
        BOOKS[book_id]["available"] = False

    return success_response(
        BORROWING_RECORDS[record_id],
        f"Borrowed successfully. Please return by {due_date.strftime('%d %b %Y')}.",
    )


# ---------------------------------------------------------
# ENDPOINT 3: POST /return  -- Return a book
# ---------------------------------------------------------

async def post_return(record_id: str) -> dict:
    """
    Process the return of a borrowed book.
    Automatically calculates any overdue fine.

    Fine formula: max(0, days_overdue) x RM 1.50

    Args:
        record_id : Unique borrowing record ID

    Returns:
        Updated record with return_date, status="returned",
        days_overdue, and fine_amount in RM.
    """
    await asyncio.sleep(0.07)

    if record_id not in BORROWING_RECORDS:
        return error_response(404, f"Record '{record_id}' not found.")

    record = BORROWING_RECORDS[record_id]

    if record["status"] == "returned":
        return error_response(409, "This book has already been returned.")

    return_date  = datetime.now()
    due_date     = datetime.fromisoformat(record["due_date"])
    days_overdue = max(0, (return_date - due_date).days)
    fine         = round(days_overdue * FINE_PER_DAY, 2)

    record["return_date"]  = return_date.isoformat()
    record["status"]       = "returned"
    record["fine_amount"]  = fine
    record["days_overdue"] = days_overdue

    book_id = record["book_id"]
    BOOKS[book_id]["available_copies"] += 1
    BOOKS[book_id]["available"] = True

    msg = "Book returned successfully."
    if fine > 0:
        msg += f" Overdue fine: RM {fine:.2f} ({days_overdue} day(s) late)."

    return success_response(record, msg)


# ---------------------------------------------------------
# ENDPOINT 4: GET /overdue  -- Track overdue loans
# ---------------------------------------------------------

async def get_overdue(user_id: Optional[str] = None) -> dict:
    """
    Return all currently overdue (unreturned, past due date) loans.
    Staff can see all records; optionally filter by user.

    Args:
        user_id : Optional student/staff ID to filter results

    Returns:
        List of overdue records with days_overdue and fine_amount.
    """
    await asyncio.sleep(0.06)

    now          = datetime.now()
    overdue_list : list[dict] = []

    for record in BORROWING_RECORDS.values():
        if record["status"] != "borrowed":
            continue

        due_date     = datetime.fromisoformat(record["due_date"])
        days_overdue = (now - due_date).days

        if days_overdue <= 0:
            continue

        if user_id and record["user_id"] != user_id:
            continue

        overdue_list.append({
            **record,
            "days_overdue": days_overdue,
            "fine_amount" : round(days_overdue * FINE_PER_DAY, 2),
        })

    if not overdue_list:
        return success_response([], "No overdue records found.")

    total_fines = sum(r["fine_amount"] for r in overdue_list)
    return success_response(
        overdue_list,
        f"{len(overdue_list)} overdue record(s). Total fines: RM {total_fines:.2f}.",
    )


# ---------------------------------------------------------
# ENDPOINT 5: GET /history  -- User borrowing history
# ---------------------------------------------------------

async def get_history(user_id: str) -> dict:
    """
    Retrieve the complete borrowing history for a specific user,
    sorted by borrow_date descending (most recent first).

    Args:
        user_id : Registered student/staff ID (e.g. "STU-2024-001")

    Returns:
        All borrowing records for the user plus a summary:
        total borrowed, active loans, total fines paid.
    """
    await asyncio.sleep(0.05)

    if not user_id or not user_id.strip():
        return error_response(400, "user_id is required.")

    records = [
        rec for rec in BORROWING_RECORDS.values()
        if rec["user_id"] == user_id
    ]

    if not records:
        return error_response(404, f"No borrowing history found for user '{user_id}'.")

    records_sorted = sorted(records, key=lambda r: r["borrow_date"], reverse=True)
    total_fines    = sum(r["fine_amount"] for r in records_sorted)
    active_loans   = sum(1 for r in records_sorted if r["status"] == "borrowed")

    return success_response(
        {
            "user_id"        : user_id,
            "total_borrowed" : len(records_sorted),
            "active_loans"   : active_loans,
            "total_fines_rm" : round(total_fines, 2),
            "records"        : records_sorted,
        },
        f"History for {user_id}: {len(records_sorted)} loan(s), RM {total_fines:.2f} in fines.",
    )


# ---------------------------------------------------------
# CONCURRENT SIMULATION
# ---------------------------------------------------------

def print_section(title: str) -> None:
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print("─" * 60)


async def simulate_concurrent_borrowing() -> None:
    """
    Demonstrates concurrent library operations across five students.
    asyncio.gather() fires all requests simultaneously so no single
    user blocks another -- essential for a busy university library.
    """
    print("\n" + "=" * 60)
    print("  LIMKOKWING LIBRARY API  |  v1.1.0  |  SIMULATION")
    print("=" * 60)

    # 1. Search
    print_section("GET /books?category=Computer+Science")
    print(json.dumps(await get_books(category="Computer Science"), indent=2))

    # 2. Five concurrent borrows
    print_section("POST /borrow  --  5 students borrowing simultaneously")
    borrow_results = await asyncio.gather(
        post_borrow("STU-2024-001", "B001"),
        post_borrow("STU-2024-002", "B002"),
        post_borrow("STU-2024-003", "B003"),
        post_borrow("STU-2024-004", "B006"),
        post_borrow("STU-2024-005", "B007"),
    )
    record_ids: list[str] = []
    for i, res in enumerate(borrow_results, 1):
        status = "OK" if res["status"] == 200 else "ERR"
        print(f"  [{status}] Student {i}: {res['message']}")
        if res["status"] == 200:
            record_ids.append(res["data"]["record_id"])

    # 3. Two concurrent returns
    if len(record_ids) >= 2:
        print_section("POST /return  --  2 students returning simultaneously")
        return_results = await asyncio.gather(*[post_return(rid) for rid in record_ids[:2]])
        for i, res in enumerate(return_results, 1):
            print(f"  [OK] Student {i}: {res['message']}")

    # 4. Overdue check
    print_section("GET /overdue")
    print(json.dumps(await get_overdue(), indent=2))

    # 5. History
    print_section("GET /history?user_id=STU-2024-001")
    print(json.dumps(await get_history("STU-2024-001"), indent=2))

    # 6. Error cases
    print_section("POST /borrow  --  ERROR: book does not exist")
    print(json.dumps(await post_borrow("STU-2024-001", "B999"), indent=2))

    print_section("POST /borrow  --  ERROR: duplicate active loan")
    print(json.dumps(await post_borrow("STU-2024-003", "B003"), indent=2))

    print("\n" + "=" * 60)
    print("  SIMULATION COMPLETE")
    print("=" * 60 + "\n")


# ---------------------------------------------------------
# Entry Point
# ---------------------------------------------------------

if __name__ == "__main__":
    asyncio.run(simulate_concurrent_borrowing())
