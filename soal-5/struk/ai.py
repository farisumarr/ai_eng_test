import base64
import json
import os
from datetime import date
from pathlib import Path

from django.db.models import Sum
from dotenv import load_dotenv
from openai import OpenAI

from .models import StrukItem, Struk

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

MODEL = os.getenv("OPENAI_MODEL", "gpt-6.3-astra")   # for computer vision
MODEL_CHAT = os.getenv("OPENAI_MODEL_CHAT", "gpt-5.6-terra") # for reasoning & answering chat
# https://platform.openai.com/docs/guides/images-vision?api-mode=chat
# https://platform.openai.com/docs/guides/reasoning


def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


READ_IMAGE_PROMPT = """
Ini gambar struk pesanan makanan online. Ambil datanya, balas HANYA dalam JSON seperti ini:
{
  "nama_toko": "nama restoran",
  "tanggal": "YYYY-MM-DD",
  "total": 123000,
  "items": [
    {"nama": "nama makanan", "jumlah": 1, "harga": 25000}
  ]
}
"harga" = harga total baris itu. "total" = total bayar. Angka tanpa titik dan tanpa "Rp".
"""
def read_struk(image_path):
    base64_image = encode_image(image_path)

    client = OpenAI()
    completion = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": READ_IMAGE_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{base64_image}"},
                    },
                ],
            }
        ],
    )

    # print(completion.choices[0].message.content)
    hasil = json.loads(completion.choices[0].message.content)
    return hasil


# ---------- tools ----------
def cari_makanan(tanggal_mulai, tanggal_akhir, nama_makanan=""):
    items = StrukItem.objects.filter(
        struk__tanggal__gte=tanggal_mulai,
        struk__tanggal__lte=tanggal_akhir
    )
    if nama_makanan != "":
        items = items.filter(nama__icontains=nama_makanan)

    hasil = []
    for item in items:
        hasil.append({
            "tanggal": str(item.struk.tanggal),
            "toko": item.struk.nama_toko,
            "makanan": item.nama,
            "jumlah": item.jumlah,
            "harga": item.harga,
        })
    return hasil


def total_pengeluaran(tanggal_mulai, tanggal_akhir):
    struk = Struk.objects.filter(tanggal__gte=tanggal_mulai, tanggal__lte=tanggal_akhir)
    total = struk.aggregate(Sum("total"))["total__sum"]
    if total is None: 
        total = 0
    return {"jumlah_struk": struk.count(), "total_rupiah": total}


tools = [
    {
        "type": "function",
        "function": {
            "name": "cari_makanan",
            "description": "Cari makanan yang dibeli di rentang tanggal. Bisa difilter nama makanan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "tanggal_mulai": {"type": "string", "description": "Format YYYY-MM-DD"},
                    "tanggal_akhir": {"type": "string", "description": "Format YYYY-MM-DD"},
                    "nama_makanan": {"type": "string", "description": "Contoh: hamburger. Kosongkan kalau semua makanan"},
                },
                "required": ["tanggal_mulai", "tanggal_akhir"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_pengeluaran",
            "description": "Hitung total uang yang dikeluarkan untuk makanan di rentang tanggal.",
            "parameters": {
                "type": "object",
                "properties": {
                    "tanggal_mulai": {"type": "string", "description": "Format YYYY-MM-DD"},
                    "tanggal_akhir": {"type": "string", "description": "Format YYYY-MM-DD"},
                },
                "required": ["tanggal_mulai", "tanggal_akhir"],
            },
        },
    },
]


def jalankan_tool(nama, args):
    if nama == "cari_makanan":
        return cari_makanan(args["tanggal_mulai"], args["tanggal_akhir"], args.get("nama_makanan", ""))
    elif nama == "total_pengeluaran":
        return total_pengeluaran(args["tanggal_mulai"], args["tanggal_akhir"])
    else:
        return {"error": "tool tidak dikenal"}


# ---------- tanya AI ----------
def tanya_ai(question):

    # update konteks hari ini
    hari_ini = date.today()

    messages = [
        {
            "role": "system",
            "content": f"Kamu asisten catatan makanan. Hari ini {hari_ini} ({hari_ini:%A}). "
                       "Pakai tools untuk ambil data. Jawab dalam bahasa yang sama dengan user dengan informatif."
                       "Tulis uang dalam format Rp.",
        },
        {"role": "user", "content": question}
    ]

    client = OpenAI()

    # Call 1 -> ask pertama
    response = client.chat.completions.create(
        model=MODEL_CHAT,
        messages=messages,
        tools=tools,
        reasoning_effort="none",
    )
    messages.append(response.choices[0].message)

    # tool calling
    tool_used = []
    tool_calls = response.choices[0].message.tool_calls
    if tool_calls is None:
        tool_calls = []

    for tool_call in tool_calls:
        args = json.loads(tool_call.function.arguments)
        print("LLM minta tool:", tool_call.function.name, args)

        hasil = jalankan_tool(tool_call.function.name, args)
        # print("hasil tool:", hasil)
        tool_used.append({"nama": tool_call.function.name, "args": args, "hasil": hasil})

        # hasilnya dikirim balik ke LLM
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(hasil),
        })

    # ga pake tool
    if len(tool_used) == 0:
        print("tidak ada tool yang dipanggil")
        return response.choices[0].message.content, tool_used

    # call kedua: LLM bikin jawaban dari hasil tool
    response = client.chat.completions.create(
        model=MODEL_CHAT,
        messages=messages,
        tools=tools,
        reasoning_effort="none",
    )

    # TODO:  handle kalo LLM minta tool lg di call kedua -> blm perlu
    return response.choices[0].message.content, tool_used


# References
# OpenAI Docs https://developers.openai.com/api/docs
# Chat mode https://platform.openai.com/docs/guides/function-calling?api-mode=chat
# Analyze image https://developers.openai.com/api/docs/guides/images-vision?api-mode=responses#analyze-images
# Tool calling https://developers.openai.com/api/docs/guides/tools