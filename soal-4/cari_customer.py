import csv
import math
import time
import zlib
from pathlib import Path

# Di soal ini, kita pakai data 100k customer
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "customers-100000.csv"
VECTOR_SIZE = 512 
TOP_K = 5 # top K similar cos
QDRANT_READY = True # True kalau Qdrant di Docker sudah jalan


# Cosine similarity
def dot_product(a, b):
    total = 0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total

def norm(a):
    total = 0
    for angka in a:
        total += angka * angka
    return math.sqrt(total)

def cosine_similarity(a, b):
    norm_a = norm(a)
    norm_b = norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0
    return dot_product(a, b) / (norm_a * norm_b)


# Trigram untuk slice kata jadi per 3 huruf max
# Contoh: "Jared" -> ["  j", " ja", "jar", "are", "red", "ed "]
def trigram(teks):
    teks = "  " + teks.lower() + " "
    output = []
    for i in range(len(teks) - 2):
        output.append(teks[i:i + 3])
    return output

# Hashing dari teks trigram jadi bytes & dimodulo 512 untuk dapet urutan vector
def vector_num(trigram_teks):
    return zlib.crc32(trigram_teks.encode()) % VECTOR_SIZE


def vectorize(nama, company, negara):
    vector = [0] * VECTOR_SIZE

    # add label kolom|, so nama ga dicari di negara/company dsb.
    # nama "Jordan"  != negara "Jordan"
    if nama != "":
        for trigram_teks in trigram(nama):
            vector[vector_num("nama|" + trigram_teks)] += 1
    if company != "":
        for trigram_teks in trigram(company):
            vector[vector_num("company|" + trigram_teks)] += 1
    if negara != "":
        for trigram_teks in trigram(negara):
            vector[vector_num("negara|" + trigram_teks)] += 1

    return vector


# Use stream method
def read_customer():
    customer_list = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            customer_list.append({
                "index": int(row["Index"]),
                "nama": row["First Name"] + " " + row["Last Name"],
                "company": row["Company"],
                "negara": row["Country"],
            })
    return customer_list


# Metode 1: Manual 
def manual_search(vector_input, customer_list, semua_vector):
    output = []
    for i in range(len(customer_list)):
        skor = cosine_similarity(vector_input, semua_vector[i])
        output.append((skor, customer_list[i]))

    output = sorted(output, key=lambda x: x[0], reverse=True)
    return output[:TOP_K]


# Setup Metode 2
# docker run -d --name qdrant -p 6333:6333 qdrant/qdrant
def setup_qdrant(customer_list, semua_vector):
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams

    client = QdrantClient(url="http://localhost:6333")

    # rewrite collection sebelumnya
    if client.collection_exists(collection_name="customer"):
        client.delete_collection(collection_name="customer")

    client.create_collection(
        collection_name="customer",
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )

    # upload per 1000
    points = []
    for i in range(len(customer_list)):
        points.append(PointStruct(id=customer_list[i]["index"], vector=semua_vector[i], payload=customer_list[i]))
        if len(points) == 1000 or i == len(customer_list) - 1:
            client.upsert(collection_name="customer", wait=True, points=points) #upsert = update & insert
            points = []

    return client

# Metode 2: Qdrant -> deploy di docker
def qdrant_search(client, vector_input):
    search_result = client.query_points(
        collection_name="customer",
        query=vector_input,
        with_payload=True,
        limit=TOP_K,
    ).points

    output = []
    for point in search_result:
        output.append((point.score, point.payload))
    return output


def display(output):
    for skor, c in output:
        print(f"  {skor:.4f}  #{c['index']:<6} {c['nama']:<25} {c['company']:<30} {c['negara']}")


def main():
    mulai = time.perf_counter()
    customer_list = read_customer()
    semua_vector = []
    for c in customer_list:
        semua_vector.append(vectorize(c["nama"], c["company"], c["negara"]))
    print(f"Total customer    : {len(customer_list):,}")
    print(f"Panjang vector    : {VECTOR_SIZE}")
    print(f"Waktu buat vector : {time.perf_counter() - mulai:.1f} detik")

    client = None
    if QDRANT_READY:
        mulai = time.perf_counter()
        client = setup_qdrant(customer_list, semua_vector) # input Qdrant ke object
        print(f"Upload Qdrant     : {time.perf_counter() - mulai:.1f} detik")

    while True:
        print("\n--- input all Null to exit ---")
        nama = input("Nama    : ")
        company = input("Company : ")
        negara = input("Negara  : ")
        if nama == "" and company == "" and negara == "":
            break

        # Text to vector from input
        vector_input = vectorize(nama, company, negara)

        mulai = time.perf_counter()
        if client is None:
            output = manual_search(vector_input, customer_list, semua_vector)
            print(f"\n=== Manual ({time.perf_counter() - mulai:.2f} detik) ===")
            display(output)

        if client is not None:
            mulai = time.perf_counter()
            output = qdrant_search(client, vector_input)
            print(f"\n=== Qdrant ({time.perf_counter() - mulai:.3f} detik) ===")
            display(output)


if __name__ == "__main__":
    main()


# References
# Statquest (cosine similarity) https://www.youtube.com/watch?v=e9U0QAFbfLI
# Feature hashing https://en.wikipedia.org/wiki/Feature_hashing
# csv.DictReader https://docs.python.org/3/library/csv.html#csv.DictReader
# zlib.crc32 https://docs.python.org/3/library/zlib.html#zlib.crc32
# Sorting https://docs.python.org/3/howto/sorting.html#key-functions
# Qdrant Quickstart https://qdrant.tech/documentation/quickstart/
# Trigram https://medium.com/@sinha.raunak/the-simplest-language-model-character-level-trigram-beaac4c344ef
