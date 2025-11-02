import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


conn = sqlite3.connect("yemekhane.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS ogrenciler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL,
    soyad TEXT NOT NULL,
    sinif TEXT NOT NULL,
    tur TEXT CHECK(tur IN ('Pansiyon', 'Normal')) NOT NULL,
    fiyat REAL NOT NULL
)
""")
conn.commit()


def ogrenci_ekle(ad, soyad, sinif, tur, fiyat):
    cursor.execute(
        "INSERT INTO ogrenciler (ad, soyad, sinif, tur, fiyat) VALUES (?, ?, ?, ?, ?)",
        (ad, soyad, sinif, tur, fiyat)
    )
    conn.commit()
    messagebox.showinfo("Başarılı", f"{ad} {soyad} eklendi!")
    ogrencileri_listele()
    form_temizle()

def ogrencileri_listele():
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT * FROM ogrenciler")
    for ogrenci in cursor.fetchall():
        tree.insert("", "end", values=ogrenci)

def form_temizle():
    ad_var.set("")
    soyad_var.set("")
    sinif_var.set("")
    tur_var.set("")
    fiyat_var.set("")

def ekle_buton():
    try:
        fiyat = float(fiyat_var.get())
    except ValueError:
        messagebox.showerror("Hata", "Fiyat sayısal olmalıdır!")
        return
    if not all([ad_var.get(), soyad_var.get(), sinif_var.get(), tur_var.get()]):
        messagebox.showerror("Hata", "Tüm alanları doldurun!")
        return
    ogrenci_ekle(ad_var.get(), soyad_var.get(), sinif_var.get(), tur_var.get(), fiyat)

def secili_getir(event):
    secim = tree.focus()
    if secim:
        data = tree.item(secim)['values']
        ad_var.set(data[1])
        soyad_var.set(data[2])
        sinif_var.set(data[3])
        tur_var.set(data[4])
        fiyat_var.set(data[5])

def guncelle_buton():
    secim = tree.focus()
    if not secim:
        messagebox.showerror("Hata", "Önce güncellenecek öğrenciyi seçin!")
        return
    try:
        fiyat = float(fiyat_var.get())
    except ValueError:
        messagebox.showerror("Hata", "Fiyat sayısal olmalıdır!")
        return
    cursor.execute("""
        UPDATE ogrenciler SET ad=?, soyad=?, sinif=?, tur=?, fiyat=? WHERE id=?
    """, (ad_var.get(), soyad_var.get(), sinif_var.get(), tur_var.get(), fiyat, tree.item(secim)['values'][0]))
    conn.commit()
    messagebox.showinfo("Başarılı", "Öğrenci güncellendi!")
    ogrencileri_listele()
    form_temizle()

def sil_buton():
    secim = tree.focus()
    if not secim:
        messagebox.showerror("Hata", "Önce silinecek öğrenciyi seçin!")
        return
    cevap = messagebox.askyesno("Onay", "Seçili öğrenciyi silmek istediğinize emin misiniz?")
    if cevap:
        cursor.execute("DELETE FROM ogrenciler WHERE id=?", (tree.item(secim)['values'][0],))
        conn.commit()
        messagebox.showinfo("Başarılı", "Öğrenci silindi!")
        ogrencileri_listele()
        form_temizle()


root = tk.Tk()
root.title("Yemekhane Otomasyonu")
root.geometry("750x550")
root.resizable(False, False)


style = ttk.Style()
style.theme_use('clam')
style.configure("TLabel", font=("Arial", 11))
style.configure("TButton", font=("Arial", 11), padding=5)
style.configure("TEntry", font=("Arial", 11))
style.configure("Treeview.Heading", font=("Arial", 11, "bold"))


ad_var = tk.StringVar()
soyad_var = tk.StringVar()
sinif_var = tk.StringVar()
tur_var = tk.StringVar()
fiyat_var = tk.StringVar()


form_frame = ttk.LabelFrame(root, text="Öğrenci Bilgileri", padding=10)
form_frame.place(x=20, y=20, width=710, height=180)

ttk.Label(form_frame, text="Ad:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
ttk.Entry(form_frame, textvariable=ad_var).grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form_frame, text="Soyad:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
ttk.Entry(form_frame, textvariable=soyad_var).grid(row=0, column=3, padx=5, pady=5)

ttk.Label(form_frame, text="Sınıf:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
ttk.Entry(form_frame, textvariable=sinif_var).grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form_frame, text="Tür:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
tur_combobox = ttk.Combobox(form_frame, textvariable=tur_var, values=["Pansiyon", "Normal"], state="readonly")
tur_combobox.grid(row=1, column=3, padx=5, pady=5)

ttk.Label(form_frame, text="Fiyat:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
ttk.Entry(form_frame, textvariable=fiyat_var).grid(row=2, column=1, padx=5, pady=5)

ttk.Button(form_frame, text="Ekle", command=ekle_buton).grid(row=2, column=2, padx=5, pady=10)
ttk.Button(form_frame, text="Güncelle", command=guncelle_buton).grid(row=2, column=3, padx=5, pady=10)
ttk.Button(form_frame, text="Sil", command=sil_buton).grid(row=2, column=4, padx=5, pady=10)


tree_frame = ttk.Frame(root)
tree_frame.place(x=20, y=220, width=710, height=300)

columns = ("id", "ad", "soyad", "sinif", "tur", "fiyat")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100, anchor="center")
tree.pack(fill="both", expand=True)
tree.bind("<ButtonRelease-1>", secili_getir)

ogrencileri_listele()
root.mainloop()
conn.close()
