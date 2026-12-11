import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date

from db import init_db
import models as m

#  Поставщики
class SuppliersTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()
        self.refresh()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Добавить", command=self.add).pack(side="left", padx=2)
        ttk.Button(top, text="Изменить", command=self.edit).pack(side="left", padx=2)
        ttk.Button(top, text="Удалить", command=self.delete).pack(side="left", padx=2)
        ttk.Button(top, text="Обновить", command=self.refresh).pack(side="left", padx=2)

        cols = ("id", "name", "contact", "phone", "email", "address")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=18)
        headers = ("ID", "ФИО", "Контакт", "Телефон", "Email", "Адрес")
        widths = (50, 220, 150, 130, 170, 200)
        for c, h, w in zip(cols, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=6)

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in m.list_suppliers():
            self.tree.insert("", "end", values=(
                r["id"], r["name"], r["contact_person"] or "",
                r["phone"] or "", r["email"] or "", r["address"] or "",
            ))

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Инфо", "Выберите поставщика")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def add(self):
        dlg = SupplierDialog(self, "Новый поставщик")
        if dlg.result:
            try:
                m.add_supplier(**dlg.result)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def edit(self):
        sid = self.selected_id()
        if sid is None:
            return
        vals = self.tree.item(self.tree.selection()[0], "values")
        dlg = SupplierDialog(self, "Изменить поставщика", vals)
        if dlg.result:
            try:
                m.update_supplier(sid, **dlg.result)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def delete(self):
        sid = self.selected_id()
        if sid is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить поставщика?"):
            try:
                m.delete_supplier(sid)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))


class SupplierDialog(tk.Toplevel):
    def __init__(self, master, title, values=None):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        self.transient(master)

        fields = [("Фио*", "name"), ("Контатное Лицо", "contact_person"),
                  ("Телефон", "phone"), ("Email", "email"), ("Адрес", "address")]
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="e", padx=6, pady=4)
            v = tk.StringVar()
            if values:
                v.set(values[i + 1])
            self.vars[key] = v
            ttk.Entry(self, textvariable=v, width=40).grid(
                row=i, column=1, sticky="we", padx=6, pady=4)

        btns = ttk.Frame(self)
        btns.grid(row=len(fields), column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="OK", command=self.ok).pack(side="left", padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="left", padx=4)

        self.grab_set()
        self.wait_window()

    def ok(self):
        data = {k: v.get().strip() for k, v in self.vars.items()}
        if not data["name"]:
            messagebox.showwarning("Внимание", "ФИО обязательно", parent=self)
            return
        self.result = data
        self.destroy()

#  Товары
class ProductsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()
        self.refresh()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Добавить", command=self.add).pack(side="left", padx=2)
        ttk.Button(top, text="Изменить", command=self.edit).pack(side="left", padx=2)
        ttk.Button(top, text="Удалить", command=self.delete).pack(side="left", padx=2)
        ttk.Button(top, text="Обновить", command=self.refresh).pack(side="left", padx=2)

        cols = ("id", "name", "unit", "category", "min_stock", "qty")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=18)
        headers = ("ID", "Наименование", "Ед.", "Категория", "Мин. остаток", "На складе")
        widths = (50, 250, 60, 130, 110, 110)
        for c, h, w in zip(cols, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=6)

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in m.stock_report():
            self.tree.insert("", "end", values=(
                r["id"], r["name"], r["unit"], r["category"],
                r["min_stock"], r["quantity"],
            ))

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Инфо", "Выберите товар")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def add(self):
        dlg = ProductDialog(self, "Новый товар")
        if dlg.result:
            try:
                m.add_product(**dlg.result)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def edit(self):
        pid = self.selected_id()
        if pid is None:
            return
        vals = self.tree.item(self.tree.selection()[0], "values")
        dlg = ProductDialog(self, "Изменить товар", vals)
        if dlg.result:
            try:
                m.update_product(pid, **dlg.result)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def delete(self):
        pid = self.selected_id()
        if pid is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить товар?"):
            try:
                m.delete_product(pid)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))


class ProductDialog(tk.Toplevel):
    def __init__(self, master, title, values=None):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        self.transient(master)

        ttk.Label(self, text="Наименование*").grid(row=0, column=0, sticky="e", padx=6, pady=4)
        self.name = tk.StringVar(value=values[1] if values else "")
        ttk.Entry(self, textvariable=self.name, width=36).grid(row=0, column=1, padx=6, pady=4)

        ttk.Label(self, text="Ед. изм. (кг/л/шт)*").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        self.unit = tk.StringVar(value=values[2] if values else "шт")
        ttk.Entry(self, textvariable=self.unit, width=36).grid(row=1, column=1, padx=6, pady=4)

        ttk.Label(self, text="Категория").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.category = tk.StringVar(value=values[3] if values else "продукт")
        ttk.Combobox(self, textvariable=self.category,
                     values=("продукт", "расходник"), width=33,
                     state="readonly").grid(row=2, column=1, padx=6, pady=4)

        ttk.Label(self, text="Мин. остаток").grid(row=3, column=0, sticky="e", padx=6, pady=4)
        self.min_stock = tk.StringVar(value=values[4] if values else "0")
        ttk.Entry(self, textvariable=self.min_stock, width=36).grid(row=3, column=1, padx=6, pady=4)

        btns = ttk.Frame(self)
        btns.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="OK", command=self.ok).pack(side="left", padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="left", padx=4)

        self.grab_set()
        self.wait_window()

    def ok(self):
        try:
            min_stock = float(self.min_stock.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Внимание", "Мин. остаток должен быть числом", parent=self)
            return
        if not self.name.get().strip() or not self.unit.get().strip():
            messagebox.showwarning("Внимание", "Название и ед. изм. обязательны", parent=self)
            return
        self.result = {
            "name": self.name.get().strip(),
            "unit": self.unit.get().strip(),
            "category": self.category.get(),
            "min_stock": min_stock,
        }
        self.destroy()

#  Приёмка (новая накладная)

class ReceiptTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.items = []  # [(product_id, name, unit, qty, price)]
        self.build()
        self.refresh_suppliers()

    def build(self):
        header = ttk.LabelFrame(self, text="Накладная", padding=8)
        header.pack(fill="x")

        ttk.Label(header, text="Номер*").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        self.number = tk.StringVar()
        ttk.Entry(header, textvariable=self.number, width=15).grid(row=0, column=1, padx=4)

        ttk.Label(header, text="Дата").grid(row=0, column=2, sticky="e", padx=4)
        self.date = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(header, textvariable=self.date, width=13).grid(row=0, column=3, padx=4)

        ttk.Label(header, text="Поставщик*").grid(row=0, column=4, sticky="e", padx=4)
        self.supplier = ttk.Combobox(header, width=30, state="readonly")
        self.supplier.grid(row=0, column=5, padx=4)

        ttk.Label(header, text="Комментарий").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        self.comment = tk.StringVar()
        ttk.Entry(header, textvariable=self.comment, width=60).grid(
            row=1, column=1, columnspan=5, sticky="we", padx=4)

        add_frame = ttk.LabelFrame(self, text="Позиция", padding=8)
        add_frame.pack(fill="x", pady=6)
        ttk.Label(add_frame, text="Товар").grid(row=0, column=0, padx=4)
        self.product_cb = ttk.Combobox(add_frame, width=34, state="readonly")
        self.product_cb.grid(row=0, column=1, padx=4)
        ttk.Label(add_frame, text="Кол-во").grid(row=0, column=2, padx=4)
        self.qty = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.qty, width=10).grid(row=0, column=3, padx=4)
        ttk.Label(add_frame, text="Цена").grid(row=0, column=4, padx=4)
        self.price = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.price, width=10).grid(row=0, column=5, padx=4)
        ttk.Button(add_frame, text="Добавить позицию", command=self.add_item).grid(
            row=0, column=6, padx=8)
        ttk.Button(add_frame, text="Удалить позицию", command=self.remove_item).grid(
            row=0, column=7, padx=4)

        cols = ("name", "unit", "qty", "price", "sum")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c, h, w in zip(cols, ("Товар", "Ед.", "Кол-во", "Цена", "Сумма"),
                           (300, 60, 100, 100, 120)):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=6)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x")
        self.total_label = ttk.Label(bottom, text="Итого: 0.00", font=("TkDefaultFont", 11, "bold"))
        self.total_label.pack(side="left")
        ttk.Button(bottom, text="Провести накладную", command=self.post_invoice).pack(
            side="right", padx=4)
        ttk.Button(bottom, text="Очистить", command=self.reset).pack(side="right", padx=4)

    def refresh_suppliers(self):
        self.suppliers = m.list_suppliers()
        self.supplier["values"] = [f"{s['id']}: {s['name']}" for s in self.suppliers]

        self.products = m.list_products()
        self.product_cb["values"] = [
            f"{p['id']}: {p['name']} ({p['unit']})" for p in self.products
        ]

    def add_item(self):
        if not self.product_cb.get():
            messagebox.showinfo("Инфо", "Выберите товар")
            return
        try:
            pid = int(self.product_cb.get().split(":")[0])
            qty = float(self.qty.get().replace(",", "."))
            price = float(self.price.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Внимание", "Количество и цена должны быть числами")
            return
        if qty <= 0:
            messagebox.showwarning("Внимание", "Количество должно быть > 0")
            return
        p = next(x for x in self.products if x["id"] == pid)
        self.items.append((pid, p["name"], p["unit"], qty, price))
        self.qty.set("")
        self.price.set("")
        self.refresh_items()

    def remove_item(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx = self.tree.index(sel[0])
        del self.items[idx]
        self.refresh_items()

    def refresh_items(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        total = 0.0
        for pid, name, unit, qty, price in self.items:
            s = qty * price
            total += s
            self.tree.insert("", "end", values=(name, unit, qty, f"{price:.2f}", f"{s:.2f}"))
        self.total_label.config(text=f"Итого: {total:.2f}")

    def post_invoice(self):
        if not self.number.get().strip():
            messagebox.showwarning("Внимание", "Укажите номер накладной")
            return
        if not self.supplier.get():
            messagebox.showwarning("Внимание", "Выберите поставщика")
            return
        if not self.items:
            messagebox.showwarning("Внимание", "Накладная пустая")
            return
        try:
            sid = int(self.supplier.get().split(":")[0])
            m.create_invoice(
                self.number.get().strip(),
                sid,
                [(pid, qty, price) for pid, _, _, qty, price in self.items],
                self.date.get().strip() or None,
                self.comment.get().strip(),
            )
            messagebox.showinfo("Готово", "Накладная проведена, склад обновлён")
            self.reset()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def reset(self):
        self.items.clear()
        self.refresh_items()
        self.number.set("")
        self.comment.set("")
        self.qty.set("")
        self.price.set("")

#  Списание

class WriteOffTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()
        self.refresh()

    def build(self):
        form = ttk.LabelFrame(self, text="Списание", padding=8)
        form.pack(fill="x")

        ttk.Label(form, text="Товар").grid(row=0, column=0, sticky="e", padx=4)
        self.product_cb = ttk.Combobox(form, width=40, state="readonly")
        self.product_cb.grid(row=0, column=1, padx=4)
        self.product_cb.bind("<<ComboboxSelected>>", self.show_stock)

        ttk.Label(form, text="Кол-во").grid(row=0, column=2, sticky="e", padx=4)
        self.qty = tk.StringVar()
        ttk.Entry(form, textvariable=self.qty, width=12).grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Причина").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        self.reason = tk.StringVar()
        ttk.Entry(form, textvariable=self.reason, width=62).grid(
            row=1, column=1, columnspan=3, sticky="we", padx=4)

        ttk.Button(form, text="Списать", command=self.do_writeoff).grid(
            row=2, column=1, sticky="w", padx=4, pady=6)
        self.stock_label = ttk.Label(form, text="", foreground="blue")
        self.stock_label.grid(row=2, column=2, columnspan=2, sticky="w")

        list_frame = ttk.LabelFrame(self, text="Журнал списаний", padding=8)
        list_frame.pack(fill="both", expand=True, pady=6)
        cols = ("date", "product", "unit", "qty", "reason")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=14)
        for c, h, w in zip(cols, ("Дата", "Товар", "Ед.", "Кол-во", "Причина"),
                           (100, 250, 60, 100, 300)):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

    def refresh(self):
        self.products = m.list_products()
        self.product_cb["values"] = [
            f"{p['id']}: {p['name']} ({p['unit']})" for p in self.products
        ]
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in m.list_writeoffs():
            self.tree.insert("", "end", values=(
                r["date"], r["product"], r["unit"], r["quantity"], r["reason"] or ""))

    def show_stock(self, _=None):
        if not self.product_cb.get():
            return
        pid = int(self.product_cb.get().split(":")[0])
        row = next((x for x in m.stock_report() if x["id"] == pid), None)
        if row:
            self.stock_label.config(
                text=f"На складе: {row['quantity']} {row['unit']}")

    def do_writeoff(self):
        if not self.product_cb.get():
            messagebox.showinfo("Инфо", "Выберите товар")
            return
        try:
            pid = int(self.product_cb.get().split(":")[0])
            qty = float(self.qty.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Внимание", "Количество должно быть числом")
            return
        try:
            m.write_off(pid, qty, self.reason.get().strip())
            messagebox.showinfo("Готово", "Списание выполнено")
            self.qty.set("")
            self.reason.set("")
            self.refresh()
            self.stock_label.config(text="")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

#  Отчёты
class ReportsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()
        self.refresh()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Обновить", command=self.refresh).pack(side="left", padx=2)
        self.only_low = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Только ниже минимума",
                        variable=self.only_low,
                        command=self.refresh).pack(side="left", padx=12)
        self.summary = ttk.Label(top, text="", foreground="blue")
        self.summary.pack(side="right", padx=8)

        cols = ("id", "name", "unit", "category", "qty", "min_stock", "status")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=20)
        for c, h, w in zip(cols,
                           ("ID", "Наименование", "Ед.", "Категория",
                            "Остаток", "Мин.", "Статус"),
                           (50, 280, 60, 120, 100, 80, 140)):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, pady=6)

        self.tree.tag_configure("low", background="#ffe0e0")

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = m.stock_report()
        total_pos = len(rows)
        low_count = 0
        for r in rows:
            is_low = r["quantity"] <= r["min_stock"]
            if is_low:
                low_count += 1
            if self.only_low.get() and not is_low:
                continue
            status = "⚠ ниже минимума" if is_low else "OK"
            tags = ("low",) if is_low else ()
            self.tree.insert("", "end", values=(
                r["id"], r["name"], r["unit"], r["category"],
                r["quantity"], r["min_stock"], status,
            ), tags=tags)
        self.summary.config(
            text=f"Всего позиций: {total_pos} | ниже минимума: {low_count}")
        
#Главное окно
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Учёт поставок — гостиничный комплекс")
        self.geometry("1050x650")
        self.minsize(900, 560)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=6, pady=6)

        self.tabs = {}
        for name, cls in (("Товары/Склад", ProductsTab),
                          ("Приёмка", ReceiptTab),
                          ("Списание", WriteOffTab),
                          ("Отчёты", ReportsTab),
                          ("Поставщики", SuppliersTab)):
            tab = cls(nb)
            nb.add(tab, text=name)
            self.tabs[name] = tab

        # при переходе на вкладку — обновляем данные
        nb.bind("<<NotebookTabChanged>>", self.on_tab_change)

    def on_tab_change(self, event):
        nb = event.widget
        idx = nb.index(nb.select())
        tab = nb.nametowidget(nb.tabs()[idx])
        if hasattr(tab, "refresh"):
            tab.refresh()
        if hasattr(tab, "refresh_suppliers"):
            tab.refresh_suppliers()


if __name__ == "__main__":
    init_db()
    App().mainloop()
