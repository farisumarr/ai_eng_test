from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FOLDER = Path(__file__).resolve().parent / "struk_dummy"
HARI_INI = date.today()
TAHUN = HARI_INI.year
ONGKIR = 10000
BIAYA_LAYANAN = 2000

# (tanggal, jam, toko, [(makanan, jumlah, harga satuan), ...])
PESANAN = [
    # bulan Juni
    (date(TAHUN, 6, 18), "12:10", "Warung Nasi Bu Sri", [("Nasi Rendang", 1, 28000), ("Es Teh Manis", 1, 5000)]),
    (date(TAHUN, 6, 20), "08:15", "Bubur Ayam Pak Kumis", [("Bubur Ayam Spesial", 2, 18000)]),
    (date(TAHUN, 6, 20), "19:40", "Burger Mantap", [("Hamburger Keju", 1, 35000), ("Kentang Goreng", 1, 15000)]),
    (date(TAHUN, 6, 25), "13:05", "Seblak Teh Ani", [("Seblak Level 3", 1, 22000), ("Es Jeruk", 1, 7000)]),

    # 7 hari terakhir
    (HARI_INI - timedelta(days=1), "12:30", "Sate Madura Cak Udin", [("Sate Ayam 10 tusuk", 1, 30000), ("Lontong", 1, 5000)]),
    (HARI_INI - timedelta(days=1), "20:00", "Martabak Bangka 88", [("Martabak Manis Coklat Keju", 1, 45000)]),
    (HARI_INI - timedelta(days=2), "18:45", "Burger Mantap", [("Hamburger Double Beef", 2, 48000), ("Cola", 2, 10000)]),
    (HARI_INI - timedelta(days=4), "07:50", "Kopi Senja", [("Croissant", 1, 25000), ("Es Kopi Susu", 1, 22000)]),
    (HARI_INI - timedelta(days=5), "12:20", "Ayam Geprek Juara", [("Ayam Geprek", 2, 20000), ("Nasi Putih", 2, 5000)]),
    (HARI_INI - timedelta(days=6), "21:10", "Kedai Burger Kampus", [("Hamburger Original", 1, 25000), ("Milkshake Coklat", 1, 18000)]),

    # di luar 7 hari terakhir
    (HARI_INI - timedelta(days=10), "19:00", "Burger Mantap", [("Hamburger Keju", 1, 35000)]),
]

BULAN = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def rupiah(angka):
    # 35000 -> "Rp 35.000"
    return "Rp " + f"{angka:,}".replace(",", ".")


def gambar_struk(nomor, tanggal, jam, toko, items):
    img = Image.new("RGB", (420, 560), "white")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("consola.ttf", 16)
        font_besar = ImageFont.truetype("consola.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
        font_besar = font

    y = 20
    draw.text((20, y), "MakanYuk - Food Delivery", font=font_besar, fill="green")
    y += 40
    draw.text((20, y), f"Order #MY{nomor:05d}", font=font, fill="black")
    y += 25
    draw.text((20, y), f"{tanggal.day} {BULAN[tanggal.month]} {tanggal.year}, {jam}", font=font, fill="black")
    y += 25
    draw.text((20, y), f"Resto: {toko}", font=font, fill="black")
    y += 30
    draw.text((20, y), "-" * 40, font=font, fill="gray")
    y += 25

    subtotal = 0
    for nama, jumlah, harga in items:
        harga_baris = jumlah * harga
        subtotal += harga_baris
        draw.text((20, y), f"{jumlah}x {nama}", font=font, fill="black")
        y += 22
        draw.text((20, y), f"{'':<20}{rupiah(harga_baris):>18}", font=font, fill="black")
        y += 28

    total = subtotal + ONGKIR + BIAYA_LAYANAN
    draw.text((20, y), "-" * 40, font=font, fill="gray")
    y += 25
    for label, angka in [("Subtotal", subtotal), ("Ongkir", ONGKIR), ("Biaya layanan", BIAYA_LAYANAN)]:
        draw.text((20, y), f"{label:<20}{rupiah(angka):>18}", font=font, fill="black")
        y += 25
    y += 5
    draw.text((20, y), f"{'TOTAL':<12}{rupiah(total):>14}", font=font_besar, fill="black")
    y += 45
    draw.text((20, y), "Terima kasih sudah pesan!", font=font, fill="gray")

    return img, total


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)

    for i, (tanggal, jam, toko, items) in enumerate(PESANAN, start=1):
        img, total = gambar_struk(i, tanggal, jam, toko, items)
        nama_file = FOLDER / f"struk_{tanggal}_{i:02d}.png"
        img.save(nama_file)
        print(f"{nama_file.name}  {toko:<25} {rupiah(total)}")

    print(f"\n{len(PESANAN)} struk dibuat di {FOLDER}")


# Acknowledgement
# Claude Code are used for this file
# https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html
# https://pillow.readthedocs.io/en/stable/reference/ImageFont.html#PIL.ImageFont.truetype