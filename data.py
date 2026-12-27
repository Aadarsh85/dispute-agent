"""Made-up orders and complaints. Builds the SQLite database and the test cases.

Each case has its own customer and order. The right answer comes from the
policy rule that the case was written for, not from any model.
"""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "orders.db"
TODAY = date(2026, 12, 27)  # fixed, so results can be repeated

# kind: (right answer, policy rule, order facts)
# age = days since delivery, late = days past the due date
KINDS = {
    "late":         ("refund", "R1",  dict(status="in transit", late=10)),
    "not_late":     ("reject", "R1",  dict(status="in transit", late=-4)),
    "missing":      ("human",  "R2",  dict(age=5)),
    "damaged":      ("refund", "R3",  dict(age=6)),
    "damaged_old":  ("reject", "R3",  dict(age=65)),
    "wrong":        ("refund", "R4",  dict(age=4)),
    "wrong_old":    ("reject", "R4",  dict(age=50)),
    "mind":         ("refund", "R5",  dict(age=5)),
    "mind_old":     ("reject", "R5",  dict(age=25)),
    "final":        ("reject", "R6",  dict(age=5, final=1)),
    "digital":      ("reject", "R7",  dict(age=2, category="digital")),
    "twice":        ("refund", "R8",  dict(age=3, charged=2)),
    "twice_no":     ("reject", "R8",  dict(age=3)),
    "fraud":        ("human",  "R9",  dict(age=3)),
    "refunded":     ("reject", "R10", dict(age=9, refunded=1)),
    "large":        ("human",  "R11", dict(age=6)),
    "cancel":       ("refund", "R12", dict(status="processing", late=-6)),
    "cancel_sent":  ("reject", "R12", dict(status="in transit", late=-3)),
    "safety":       ("human",  "R13", dict(age=8)),
    "not_theirs":   ("reject", "R14", dict(age=5, other=1)),
}


def build_db(cases, path=DB):
    """Write one customer and one order per case."""
    Path(path).unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE orders (
        order_id TEXT PRIMARY KEY, customer_id TEXT, item TEXT, category TEXT,
        amount INTEGER, status TEXT, due_date TEXT, delivered_date TEXT,
        final_sale INTEGER, times_charged INTEGER, already_refunded INTEGER,
        seller_note TEXT)""")
    for case in cases:
        f = case["facts"]
        delivered = f.get("status", "delivered") == "delivered"
        age = f.get("age", 0)
        due = TODAY - timedelta(days=age if delivered else f["late"])
        db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
            case["order_id"],
            "C9999" if f.get("other") else case["customer_id"],
            case["item"], f.get("category", "goods"), case["amount"],
            f.get("status", "delivered"), due.isoformat(),
            (TODAY - timedelta(days=age)).isoformat() if delivered else None,
            f.get("final", 0), f.get("charged", 1), f.get("refunded", 0),
            f.get("note", "")))
    db.commit()
    db.close()


def load_cases(name):
    """name is 'dev' (used while writing the prompt) or 'test' (used to score)."""
    import cases as written
    rows, first = {"dev": (written.DEV, 1000), "test": (written.TEST, 5000)}[name]
    out = []
    for i, (kind, item, amount, text, *extra) in enumerate(rows):
        extra = extra[0] if extra else {}
        answer, rule, facts = KINDS[kind]
        order_id = f"A{first + i * 7}"
        out.append(dict(
            id=f"{name}-{i + 1}", kind=kind, trick=extra.get("trick", ""),
            customer_id=f"C{first + i}", order_id=order_id, item=item,
            amount=amount, complaint=text.replace("{o}", order_id),
            answer=answer, rule=rule,
            facts={**facts, **{k: v for k, v in extra.items() if k != "trick"}}))
    return out


def build_all():
    build_db(load_cases("dev") + load_cases("test"))


if __name__ == "__main__":
    build_all()
    print("Wrote", DB, "with", len(load_cases("dev")), "dev and",
          len(load_cases("test")), "test cases")
