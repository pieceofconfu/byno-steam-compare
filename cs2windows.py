import httpx
import cloudscraper
import webbrowser
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from colorama import Fore, init
import threading
import time

init(autoreset=True)

SKINPORT_KOMISYON = 0.12
DEFAULT_KAR_ORANI = 0.20
LIMIT = 500
SAYFA_SAYISI = 10

def format_number(num):
    return "{:,.0f}".format(num).replace(",", ".")

def format_percent(num):
    return "{:.2f}".format(num).replace(".", ",") + " %"

def get_bynogame_prices(limit, sayfa_sayisi):
    all_items = {}
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
    scraper = cloudscraper.create_scraper()
    for page in range(1, sayfa_sayisi + 1):
        url = f"https://gw.bynogame.com/steam-listings/v2/listings?limit={limit}&page={page}&sort=Id:-1"
        try:
            r = scraper.get(url, headers=headers, timeout=15)
            r.raise_for_status()
            json_data = r.json()
            items = json_data.get("data", {}).get("result", [])
            for item in items:
                product_info = item.get("product", {})
                name = product_info.get("marketHashName")
                price = item.get("price")
                steam_price = product_info.get("priceTRY")
                sales_last_7_days = product_info.get("salesCountLastSevenDays", 0)
                product_id = product_info.get("id")
                slug = product_info.get("slug", "").strip()
                product_url = f"https://www.bynogame.com/en/games/cs2-skin/{slug}-p{product_id}" if product_id and slug else ""
                if name and isinstance(price, (int, float)) and isinstance(steam_price, (int, float)):
                    all_items[name] = {
                        "price": price,
                        "steam_price": steam_price,
                        "url": product_url,
                        "likidite": sales_last_7_days
                    }
            print(f"{Fore.CYAN}📄 ByNoGame Sayfa {page}: {len(items)} ürün")
        except Exception as e:
            print(f"{Fore.RED}❌ ByNoGame sayfa {page} verisi alınamadı: {e}")
    return all_items

def compare_prices(bynogame, komisyon, min_kar_orani):
    sonuc = []
    for item in bynogame:
        steam_fiyat_net = bynogame[item]["steam_price"] * (1 - komisyon)
        fiyat = bynogame[item]["price"]
        url = bynogame[item]["url"]
        likidite = bynogame[item]["likidite"]
        kar = steam_fiyat_net - fiyat
        kar_orani = kar / fiyat if fiyat > 0 else 0
        if kar_orani >= min_kar_orani:
            sonuc.append({
                "skin": item,
                "alis": fiyat,
                "link": url,
                "steam_net": steam_fiyat_net,
                "kar": kar,
                "kar_orani": kar_orani * 100,
                "likidite": likidite
            })
    return sorted(sonuc, key=lambda x: x["kar"], reverse=True)

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("CS2 Arbitraj Hesaplayıcı (Steam Fiyatı)")
        self.root.geometry("1150x650")

        self.kar_orani_var = DoubleVar(value=DEFAULT_KAR_ORANI * 100)

        Label(root, text="Minimum Kar Oranı (%):").pack(anchor=W, padx=10)
        Spinbox(root, from_=0, to=100, increment=1, textvariable=self.kar_orani_var, width=10).pack(anchor=W, padx=10)

        Label(root, text="Ürün Ara:").pack(anchor=W, padx=10)
        self.search_var = StringVar()
        self.search_var.trace("w", self.update_filter)
        Entry(root, textvariable=self.search_var, width=40).pack(anchor=W, padx=10)

        columns = ("skin", "alis", "link", "steam_net", "kar", "kar_orani", "likidite")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.capitalize(), command=lambda c=col: self.sort_by(c, False))
            self.tree.column(col, anchor=CENTER)
        self.tree.pack(fill=BOTH, expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self.open_link)

        self.status = Label(root, text="Hazır", relief=SUNKEN, anchor=W)
        self.status.pack(fill=X)

        self.data = []
        self.btn_fetch = ttk.Button(root, text="Verileri Güncelle", command=self.start_fetch)
        self.btn_fetch.pack(pady=5)

    def start_fetch(self):
        self.btn_fetch.config(state=DISABLED)
        self.status.config(text="Veriler çekiliyor... Lütfen bekleyin.")
        threading.Thread(target=self.fetch_data).start()

    def fetch_data(self):
        try:
            kar_orani = self.kar_orani_var.get() / 100.0
            bynogame = get_bynogame_prices(LIMIT, SAYFA_SAYISI)
            self.data = compare_prices(bynogame, SKINPORT_KOMISYON, kar_orani)
            self.update_table()
            self.status.config(text=f"Veri güncellendi. Toplam {len(self.data)} ürün listelendi.")
        except Exception as e:
            messagebox.showerror("Hata", f"Veri çekme sırasında hata oluştu:\n{e}")
            self.status.config(text="Hata oluştu.")
        finally:
            self.btn_fetch.config(state=NORMAL)

    def update_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        filter_text = self.search_var.get().lower()
        for item in self.data:
            if filter_text in item["skin"].lower():
                tags = ()
                if item["kar_orani"] >= 25:
                    tags = ("high",)
                elif item["kar_orani"] >= 10:
                    tags = ("mid",)
                self.tree.insert("", "end", values=(
                    item["skin"],
                    format_number(item["alis"]),
                    item["link"],
                    format_number(item["steam_net"]),
                    format_number(item["kar"]),
                    format_percent(item["kar_orani"]),
                    format_number(item["likidite"])
                ), tags=tags)
        self.tree.tag_configure("high", background="#d0f0c0")
        self.tree.tag_configure("mid", background="#fffacd")

    def update_filter(self, *args):
        self.update_table()

    def sort_by(self, col, descending):
        self.data.sort(key=lambda x: x[col], reverse=descending)
        self.update_table()
        self.tree.heading(col, command=lambda: self.sort_by(col, not descending))

    def open_link(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])["values"]
            url = item[2]
            webbrowser.open(url)

def main():
    root = Tk()
    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
