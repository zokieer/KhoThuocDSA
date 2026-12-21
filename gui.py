# Giao diện cửa sổ tkinter. Chỉ đọc ô nhập, gọi hàm của core và hiện kết quả.
import tkinter as tk
from tkinter import messagebox, ttk
from types import SimpleNamespace as Struct

from core.bst import height_tree
from core.dates import today, add_days, parse_date, date_text
from core.hash_table import longest_chain
from core.records import make_batch
from core.warehouse import (SUCCESS, NOT_FOUND, DUPLICATE, INVALID, NOT_ENOUGH, RECALLED, EMPTY,
                            new_warehouse, find_batch, find_expiring, search_by_name, stock_of, name_of,
                            sell_medicine, get_last_slip, undo_last_slip, recall_batch, add_batch, add_medicine)
from storage.csv_files import load_files, save_files
from storage.sample_data import generate_data

LIMIT = 500
BATCH_COLUMNS = ("Mã lô", "Tên thuốc", "Hạn dùng", "Số hộp", "Ghi chú")
TODAY = today()
w = new_warehouse()
ui = Struct()  # chứa các ô nhập, bảng kết quả và dòng thông báo


# ----- Đọc ô nhập, hiện kết quả -----

def text(entry):
    return entry.get().strip()


def code(entry):
    return text(entry).upper()


def number(entry):
    try:
        return int(text(entry))
    except ValueError:
        return -1


def say(message):
    ui.message.set(message)


# Đổi kết quả mà core trả về thành câu thông báo.
def status_text(status):
    if status == NOT_FOUND:
        return "Không tìm thấy mã này."
    if status == DUPLICATE:
        return "Mã này đã tồn tại."
    if status == INVALID:
        return "Dữ liệu không hợp lệ."
    if status == NOT_ENOUGH:
        return "Kho không đủ hàng còn hạn, chưa xuất hộp nào."
    if status == RECALLED:
        return "Lô này đã bị thu hồi từ trước."
    if status == EMPTY:
        return "Không có gì để xử lý."
    return "Thành công."


def set_columns(columns):
    ui.table.delete(*ui.table.get_children())
    ui.table["columns"] = columns
    for c in columns:
        ui.table.heading(c, text=c)
        ui.table.column(c, width=280 if c == "Tên thuốc" else 120, anchor="w")


def add_row(values):
    ui.table.insert("", "end", values=values)


def add_batch_row(b):
    add_row((b.id, name_of(w, b.med_id), date_text(b.expiry), b.qty, "Đã thu hồi" if b.recalled else ""))


def show_batches(batches):
    set_columns(BATCH_COLUMNS)
    for i in range(min(batches.size, LIMIT)):
        add_batch_row(batches.data[i])


def more(count):
    return f" Bảng chỉ hiện {LIMIT} dòng đầu." if count > LIMIT else ""


# ----- Tra cứu -----

def on_find_batch():
    b = find_batch(w, code(ui.batch_id))
    set_columns(BATCH_COLUMNS)
    if b is None:
        say(status_text(NOT_FOUND))
        return
    add_batch_row(b)
    say(f"Lô {b.id} thuộc thuốc {b.med_id}.")


def on_expiring():
    days = number(ui.days)
    if days < 0 or days > 3650:
        say(status_text(INVALID))
        return
    last = add_days(TODAY, days)
    found = find_expiring(w, TODAY, last)
    show_batches(found)
    say(f"Có {found.size} lô hết hạn từ nay đến {date_text(last)}." + more(found.size))


def on_search():
    found = search_by_name(w, text(ui.prefix))
    set_columns(("Mã thuốc", "Tên thuốc", "Còn hộp"))
    for i in range(min(found.size, LIMIT)):
        m = found.data[i]
        add_row((m.id, m.name, stock_of(w, m.id, TODAY)))
    say(f"Có {found.size} loại thuốc." + more(found.size))


# ----- Bán, hoàn tác -----

def on_sell():
    status = sell_medicine(w, code(ui.sell_med), number(ui.sell_qty), TODAY)
    if status != SUCCESS:
        say(status_text(status))
        return
    show_batches(get_last_slip(w))
    say("Đã bán. Bảng dưới là các lô đã xuất, cột Số hộp là số hộp đã lấy.")


def on_undo():
    lines = get_last_slip(w)
    if undo_last_slip(w) != SUCCESS:
        say("Chưa có phiếu xuất nào để hoàn tác.")
        return
    show_batches(lines)
    say("Đã hoàn tác phiếu xuất gần nhất. Số hộp trong bảng đã được trả về từng lô.")


# ----- Nhập kho, danh mục, thu hồi -----

def on_add_batch():
    expiry = parse_date(text(ui.new_expiry))
    qty = number(ui.new_qty)
    if expiry == -1 or qty <= 0:
        say(status_text(INVALID))
        return
    if expiry < TODAY:
        say("Lô này đã quá hạn, không nhập kho.")
        return
    status = add_batch(w, make_batch(code(ui.new_batch), code(ui.new_batch_med), expiry, qty))
    say("Đã nhập lô mới." if status == SUCCESS else status_text(status))


def on_add_medicine():
    status = add_medicine(w, code(ui.new_med), text(ui.new_med_name))
    say("Đã thêm thuốc vào danh mục." if status == SUCCESS else status_text(status))


def on_recall():
    status = recall_batch(w, code(ui.recall_id))
    say("Đã thu hồi lô. Lô này không được bán nữa." if status == SUCCESS else status_text(status))


# ----- Hệ thống -----

def on_status():
    set_columns(("Cấu trúc", "Trạng thái"))
    add_row(("Mảng động các lô", f"{w.batches.size} lô, sức chứa {w.batches.capacity}"))
    add_row(("Bảng băm mã lô", f"{w.batch_table.bucket_count} ô, ô đông nhất có {longest_chain(w.batch_table)} mã"))
    add_row(("Cây BST theo hạn dùng", f"{w.tree.size} lô trên kệ, cao {height_tree(w.tree)} tầng"))
    add_row(("Danh mục tên thuốc", f"{w.names.size} loại thuốc"))
    add_row(("Stack phiếu xuất", f"{w.slips.size} phiếu hoàn tác được"))
    say("Bảng dưới là trạng thái các cấu trúc dữ liệu.")


def on_save():
    say("Đã lưu dữ liệu." if save_files(w) else "Không ghi được file, dữ liệu chưa được lưu.")


def on_close():
    if save_files(w) or messagebox.askyesno("Lỗi lưu file", "Không ghi được file. Vẫn thoát?"):
        ui.root.destroy()


# ----- Dựng cửa sổ -----

def group(parent, title, row, column, rowspan=1):
    frame = ttk.LabelFrame(parent, text=title, padding=6)
    frame.grid(row=row, column=column, rowspan=rowspan, sticky="nsew", padx=4, pady=4)
    return frame


def field(parent, label, row):
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
    entry = ttk.Entry(parent, width=16)
    entry.grid(row=row, column=1, padx=4, pady=2)
    return entry


def button(parent, label, command, row, column=2):
    ttk.Button(parent, text=label, command=command).grid(row=row, column=column, sticky="ew", padx=4, pady=2)


def build_window():
    ui.root = tk.Tk()
    ui.root.title("Kho thuốc PharmaStock")
    top = ttk.Frame(ui.root, padding=4)
    top.pack(fill="x")
    for c in range(3):
        top.columnconfigure(c, weight=1)

    f = group(top, "Tra cứu", 0, 0)
    ui.batch_id = field(f, "Mã lô", 0)
    button(f, "Tra lô", on_find_batch, 0)
    ui.days = field(f, "Số ngày tới", 1)
    button(f, "Lô sắp hết hạn", on_expiring, 1)
    ui.prefix = field(f, "Tên thuốc", 2)
    button(f, "Tìm thuốc", on_search, 2)

    f = group(top, "Bán thuốc", 0, 1)
    ui.sell_med = field(f, "Mã thuốc", 0)
    ui.sell_qty = field(f, "Số hộp", 1)
    button(f, "Bán", on_sell, 1)
    button(f, "Hoàn tác", on_undo, 2)

    f = group(top, "Hệ thống", 0, 2, rowspan=2)
    button(f, "Trạng thái cấu trúc", on_status, 0, 0)
    button(f, "Lưu dữ liệu", on_save, 1, 0)
    ttk.Label(f, text="Đóng cửa sổ sẽ tự lưu.").grid(row=2, column=0, sticky="w", padx=4, pady=2)

    f = group(top, "Nhập lô mới", 1, 0)
    ui.new_batch = field(f, "Mã lô", 0)
    ui.new_batch_med = field(f, "Mã thuốc", 1)
    ui.new_expiry = field(f, "Hạn dùng (dd/mm/yyyy)", 2)
    ui.new_qty = field(f, "Số hộp", 3)
    button(f, "Nhập lô", on_add_batch, 3)

    f = group(top, "Danh mục và thu hồi", 1, 1)
    ui.new_med = field(f, "Mã thuốc mới", 0)
    ui.new_med_name = field(f, "Tên thuốc", 1)
    button(f, "Thêm thuốc", on_add_medicine, 1)
    ui.recall_id = field(f, "Mã lô thu hồi", 2)
    button(f, "Thu hồi", on_recall, 2)

    ui.message = tk.StringVar()
    ttk.Label(ui.root, textvariable=ui.message, padding=(10, 2), wraplength=1000).pack(fill="x")

    bottom = ttk.Frame(ui.root, padding=4)
    bottom.pack(fill="both", expand=True)
    ui.table = ttk.Treeview(bottom, show="headings", height=14)
    bar = ttk.Scrollbar(bottom, orient="vertical", command=ui.table.yview)
    ui.table.configure(yscrollcommand=bar.set)
    ui.table.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    ui.root.protocol("WM_DELETE_WINDOW", on_close)


def start_up():
    ok, skipped = load_files(w)
    if ok:
        note = f" Bỏ qua {skipped} dòng sai dữ liệu." if skipped > 0 else ""
        text = f"Đã nạp {w.batches.size} lô của {w.medicines.size} loại thuốc.{note}"
    else:
        generate_data(w, 10000, TODAY)
        text = "Chưa có file dữ liệu, đã tạo 10.000 lô mẫu."
    on_status()
    say(f"Hôm nay {date_text(TODAY)}. {text}")


if __name__ == "__main__":
    build_window()
    start_up()
    ui.root.mainloop()
