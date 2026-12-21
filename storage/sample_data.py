# Tạo dữ liệu giả lập. Cùng hạt giống thì luôn ra cùng một bộ dữ liệu.
import random

from core.dates import add_days
from core.dynamic_array import new_array, append
from core.records import make_batch
from core.warehouse import add_medicine, load_batches

NAMES = (
    "Paracetamol 500mg", "Paracetamol 650mg", "Paracetamol 150mg", "Amoxicillin 500mg",
    "Amoxicillin 250mg", "Ampicillin 500mg", "Azithromycin 500mg", "Azithromycin 250mg",
    "Cefixime 200mg", "Cefuroxime 500mg", "Cephalexin 500mg", "Ciprofloxacin 500mg",
    "Clarithromycin 500mg", "Levofloxacin 500mg", "Metronidazole 250mg", "Ibuprofen 400mg",
    "Ibuprofen 200mg", "Diclofenac 50mg", "Meloxicam 15mg", "Naproxen 500mg",
    "Cetirizine 10mg", "Loratadine 10mg", "Fexofenadine 180mg", "Montelukast 10mg",
    "Salbutamol 2mg", "Omeprazole 20mg", "Esomeprazole 40mg", "Pantoprazole 40mg",
    "Domperidone 10mg", "Metformin 500mg", "Metformin 850mg", "Gliclazide 30mg",
    "Glimepiride 2mg", "Amlodipine 5mg", "Losartan 50mg", "Telmisartan 40mg",
    "Valsartan 80mg", "Bisoprolol 5mg", "Furosemide 40mg", "Spironolactone 25mg",
    "Atorvastatin 20mg", "Rosuvastatin 10mg", "Simvastatin 20mg", "Clopidogrel 75mg",
    "Aspirin 81mg", "Prednisolone 5mg", "Methylprednisolone 16mg", "Levothyroxine 100mcg",
    "Vitamin C 500mg", "Vitamin B1 100mg",
)


# 500 loại thuốc (mỗi tên có 10 nhà sản xuất A đến J) và batch_count lô.
def generate_data(w, batch_count, day, seed=2026):
    rng = random.Random(seed)
    number = 1
    for name in NAMES:
        for maker in "ABCDEFGHIJ":
            add_medicine(w, f"T{number:03d}", f"{name} ({maker})")
            number += 1

    source = new_array()
    for i in range(1, batch_count + 1):
        med_id = f"T{rng.randint(1, w.medicines.size):03d}"
        expiry = add_days(day, rng.randint(1, 1095))
        append(source, make_batch(f"L{i:06d}", med_id, expiry, rng.randint(10, 500)))
    load_batches(w, source)
