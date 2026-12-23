
from datetime import date
from db import get_conn

#Поставщики

def add_supplier(name, contact_person="", phone="", email="", address=""):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO suppliers(name, contact_person, phone, email, address) VALUES (?,?,?,?,?)",
            (name, contact_person, phone, email, address),
        )

def update_supplier(sid, name, contact_person, phone, email, address):
    with get_conn() as conn:
        conn.execute(
            "UPDATE suppliers SET name=?, contact_person=?, phone=?, email=?, address=? WHERE id=?",
            (name, contact_person, phone, email, address, sid),
        )

def delete_supplier(sid):
    with get_conn() as conn:
        conn.execute("DELETE FROM suppliers WHERE id=?", (sid,))

def list_suppliers():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM suppliers ORDER BY name").fetchall()
    
#Товары
    
def add_product(name, unit, category="продукт", min_stock=0.0):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO products(name, unit, category, min_stock) VALUES (?,?,?,?)",
            (name, unit, category, min_stock),
        )
        conn.execute(
            "INSERT INTO stock(product_id, quantity) VALUES (?, 0)",
            (cur.lastrowid,),
        )


def update_product(pid, name, unit, category, min_stock):
    with get_conn() as conn:
        conn.execute(
            "UPDATE products SET name=?, unit=?, category=?, min_stock=? WHERE id=?",
            (name, unit, category, min_stock, pid),
        )


def delete_product(pid):
    with get_conn() as conn:
        conn.execute("DELETE FROM stock WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM products WHERE id=?", (pid,))


def list_products():
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM products ORDER BY category, name"
        ).fetchall()


# Накладная и приёмка

def create_invoice(number, supplier_id, items, inv_date=None, comment=""):
    """items: [(product_id, qty, price), ...]"""
    if not items:
        raise ValueError("Накладная не может быть пустой")
    inv_date = inv_date or date.today().isoformat()

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO invoices(number, supplier_id, date, comment) VALUES (?,?,?,?)",
            (number, supplier_id, inv_date, comment),
        )
        invoice_id = cur.lastrowid
        for product_id, qty, price in items:
            if qty <= 0:
                raise ValueError("Количество должно быть > 0")
            conn.execute(
                "INSERT INTO invoice_items(invoice_id, product_id, quantity, price) "
                "VALUES (?,?,?,?)",
                (invoice_id, product_id, qty, price),
            )
            conn.execute(
                "UPDATE stock SET quantity = quantity + ? WHERE product_id = ?",
                (qty, product_id),
            )
        return invoice_id


def list_invoices():
    with get_conn() as conn:
        return conn.execute("""
            SELECT i.id, i.number, i.date, s.name AS supplier,
                   IFNULL(SUM(ii.quantity * ii.price), 0) AS total
            FROM invoices i
            JOIN suppliers s ON s.id = i.supplier_id
            LEFT JOIN invoice_items ii ON ii.invoice_id = i.id
            GROUP BY i.id
            ORDER BY i.date DESC, i.id DESC
        """).fetchall()


def get_invoice_items(invoice_id):
    with get_conn() as conn:
        return conn.execute("""
            SELECT p.name, p.unit, ii.quantity, ii.price,
                   ii.quantity * ii.price AS sum
            FROM invoice_items ii
            JOIN products p ON p.id = ii.product_id
            WHERE ii.invoice_id = ?
        """, (invoice_id,)).fetchall()

#Списание
    
def write_off(product_id, quantity, reason=""):
    if quantity <= 0:
        raise ValueError("Количество должно быть > 0")
    with get_conn() as conn:
        row = conn.execute(
            "SELECT quantity FROM stock WHERE product_id=?", (product_id,)
        ).fetchone()
        if row is None:
            raise ValueError("Товар не найден на складе")
        if row["quantity"] < quantity:
            raise ValueError(f"Недостаточно на складе: доступно {row['quantity']}")
        conn.execute(
            "UPDATE stock SET quantity = quantity - ? WHERE product_id = ?",
            (quantity, product_id),
        )
        conn.execute(
            "INSERT INTO writeoffs(product_id, quantity, date, reason) VALUES (?,?,?,?)",
            (product_id, quantity, date.today().isoformat(), reason),
        )


def list_writeoffs(limit=200):
    with get_conn() as conn:
        return conn.execute("""
            SELECT w.id, w.date, p.name AS product, p.unit, w.quantity, w.reason
            FROM writeoffs w
            JOIN products p ON p.id = w.product_id
            ORDER BY w.date DESC, w.id DESC
            LIMIT ?
        """, (limit,)).fetchall()

#Отчёт

def stock_report():
    with get_conn() as conn:
        return conn.execute("""
            SELECT p.id, p.name, p.unit, p.category, p.min_stock,
                   IFNULL(s.quantity, 0) AS quantity
            FROM products p
            LEFT JOIN stock s ON s.product_id = p.id
            ORDER BY p.category, p.name
        """).fetchall()
