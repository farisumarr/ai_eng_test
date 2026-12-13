from datetime import date
from django.shortcuts import render

from .ai import read_struk, tanya_ai
from .models import StrukItem, ChatHistory, Struk


# upload struk
def upload(request):
    message = []

    if request.method == "POST":
        print("=== masuk POST upload ===")
        # print(request.FILES)

        # handle multiple file
        files = request.FILES.getlist("image")
        for file in files:
            print("file:", file.name)
            struk = Struk(image=file)
            struk.save()   
            # print(struk.image.path)

            try:
                data = read_struk(struk.image.path)
            except Exception as e:
                print("ERROR baca struk:", e)
                message.append(f"Gagal baca {file.name}: {e}")
                continue

            print("data: ", data)

            struk.nama_toko = data.get("nama_toko", "")
            # struk.tanggal = data.get("tanggal", "")
            # convert to date
            struk.tanggal = date.fromisoformat(data["tanggal"])
            struk.total = data.get("total", 0)
            struk.save()

            for item in data.get("items", []):
                # print("item:", item)
                StrukItem.objects.create(
                    struk=struk,
                    nama=item["nama"],
                    jumlah=item.get("jumlah", 1),
                    harga=item.get("harga", 0)
                )

            message.append(f"OK {file.name}: {struk.nama_toko}, {struk.tanggal}, Rp {struk.total:,}")
            # print(message)

    struk_list = Struk.objects.order_by("-tanggal")
    # print(struk_list)
    return render(request, "struk/upload.html", {"struk_list": struk_list, "message": message})


# AI chat 
def chat(request):
    prompt = ""
    answer = ""
    tool_used = []

    if request.method == "POST":
        prompt = request.POST.get("prompt", "")
        print("prompt:", prompt)

        try:
            answer, tool_used = tanya_ai(prompt)
            print("answer:", answer)
            print("tool_used:", tool_used)
        except Exception as e:
            answer = f"Error: {e}"
            print("ERROR tanya_ai:", e)

        # tool list
        list_tool = []
        for t in tool_used:
            list_tool.append(t["nama"])

        ChatHistory.objects.create(
            prompt=prompt,
            answer=answer,
            tool=", ".join(list_tool),
        )

    history = ChatHistory.objects.order_by("-dibuat")
    # print("jumlah history:", history.count())

    return render(request, "struk/chat.html", {
        "prompt": prompt,
        "answer": answer,
        "tool_used": tool_used,
        "history": history
    })

# References
# getlist multi files https://docs.djangoproject.com/en/6.0/ref/request-response/#django.http.QueryDict.getlist
