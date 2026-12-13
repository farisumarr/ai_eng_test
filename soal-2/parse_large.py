"""
Soal 2 - Parse customers-2000000.csv dengan memori rendah.

Di soal ini kita perlu ambil insight dari data yang lebih besar (dari 100k -> 2jt rows)
Insight yang perlu diambil:
1. Negara
2. Time (year)
3. Company

Kita pakai 3 metode perbandingan :
1. Naive (load all memory)
2. Chunk (batch processing) *di sini kita batch dari 2jt -> 100k per batch (20 batch))
3. Stream (row-by-row/lazy reading)
"""

import csv
import os
import platform
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd
import psutil
import subprocess

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "customers-2000000.csv"


def memory_mb():
    # Memori yang sedang dipakai proses ini (dalam MB)
    return psutil.Process().memory_info().rss / 1024**2


def peak_memory_mb():
    # Memori tertinggi yang pernah dipakai proses ini (dalam MB)
    info = psutil.Process().memory_info()
    return getattr(info, "peak_wset", info.rss) / 1024**2 


# Metode 1: Naive
def metode_naive():
    df = pd.read_csv(CSV_PATH)
    print(f"Ukuran DataFrame di memori: {df.memory_usage(deep=True).sum() / 1024**2:.0f} MB")

    negara = df["Country"].value_counts()
    tahun = df["Subscription Date"].str[:4].value_counts()
    company = df["Company"].value_counts()
    return Counter(negara.to_dict()), Counter(tahun.to_dict()), Counter(company.to_dict())


# Metode 2: Chunk (with pandas)
# https://pandas.pydata.org/docs/user_guide/io.html#iterating-through-files-chunk-by-chunk
def metode_chunk(chunksize=100000):
    negara = Counter()
    tahun = Counter()
    company = Counter()

    reader = pd.read_csv(
        CSV_PATH,
        usecols=["Country", "Subscription Date", "Company"], 
        dtype={"Country": "category", "Company" : "category"},              
        chunksize=chunksize, # 100k baris per chunk
    )

    for chunk in reader:
        negara.update(chunk["Country"].value_counts().to_dict())
        tahun.update(chunk["Subscription Date"].str[:4].value_counts().to_dict())
        company.update(chunk["Company"].value_counts().to_dict())

    return negara, tahun, company


# Metode 3: Stream (with python built in module)
# https://docs.python.org/3/library/csv.html#csv.DictReader
def metode_stream():
    negara = Counter()
    tahun = Counter()
    company = Counter()

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader: 
            negara[row["Country"]] += 1
            tahun[row["Subscription Date"][:4]] += 1
            company[row["Company"]] += 1

    return negara, tahun, company


METODE = {"naive": metode_naive, "chunk": metode_chunk, "stream": metode_stream}

# System Information
def cpu_name():
    if platform.system() == "Windows":
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                 r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return platform.processor() or "Tidak diketahui"


def gpu_name():
    if platform.system() != "Windows":
        return "Tidak diketahui"
    try:
        hasil = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_VideoController).Name"],
            capture_output=True, text=True, timeout=10,
        )
        nama = [baris.strip() for baris in hasil.stdout.splitlines() if baris.strip()]
        return ", ".join(nama) or "Tidak diketahui"
    except (OSError, subprocess.SubprocessError):
        return "Tidak diketahui"


def info_sistem():
    ram = psutil.virtual_memory()
    print("===============================")
    print("INFO SISTEM")
    print("===============================")
    print(f"Waktu eksekusi    : {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"OS                : {platform.system()} {platform.release()} ({platform.version()})")
    print(f"Processor         : {cpu_name()}")
    print(f"Core CPU          : {psutil.cpu_count(logical=False)} fisik / {psutil.cpu_count(logical=True)} logical")
    print(f"RAM total         : {ram.total / 1024**3:.1f} GB (tersedia {ram.available / 1024**3:.1f} GB saat mulai)")
    print(f"GPU               : {gpu_name()} -> TIDAK dipakai (pandas & csv jalan di CPU)")
    print(f"Python / pandas   : {platform.python_version()} / {pd.__version__}")
    print(f"File data         : {CSV_PATH.name} ({CSV_PATH.stat().st_size / 1024**2:.0f} MB di disk)")
    print("===============================")
    print()

def main(nama_method):
    print(f"=== Metode: {nama_method} ===")
    print(f"Memori awal       : {memory_mb():.0f} MB")

    mulai = time.perf_counter()
    negara, tahun, company = METODE[nama_method]()
    durasi = time.perf_counter() - mulai

    print(f"Waktu             : {durasi:.1f} detik")
    print(f"Peak memory       : {peak_memory_mb():.0f} MB")
    print(f"Total baris       : {sum(tahun.values()):,}")
    print("Top 5 negara      :", negara.most_common(5))
    print("Subscriber/tahun  :", dict(sorted(tahun.items())))
    print("Top 5 company     :", company.most_common(5))
    print()


if __name__ == "__main__":
    sub_process = os.environ.get("PARSE_CHILD") == "1"
    if not sub_process:
        info_sistem()

    # bisa put 1 nama metode di run
    if len(sys.argv) > 1:
        main(sys.argv[1])
    # no argument  - run all metode
    else:
        env_anak = {**os.environ, "PARSE_CHILD": "1"}
        for nama_method in METODE:
            subprocess.run([sys.executable, __file__, nama_method], check=True, env=env_anak)


# References
# Python Chunk https://www.youtube.com/watch?v=rvhsGXBw7Ts&t=
# Counter https://docs.python.org/3/library/collections.html#collections.Counter

