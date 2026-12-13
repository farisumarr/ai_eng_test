from django.db import models

class Struk(models.Model):
    image = models.ImageField(upload_to="struk/")
    nama_toko = models.CharField(max_length=200, blank=True)
    tanggal = models.DateField(null=True, blank=True)
    total = models.IntegerField(default=0)
    dibuat = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nama_toko} - {self.tanggal}"

class StrukItem(models.Model):
    struk = models.ForeignKey(Struk, on_delete=models.CASCADE, related_name="items")
    nama = models.CharField(max_length=200)
    jumlah = models.IntegerField(default=1)
    harga = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.jumlah}x {self.nama}"

class ChatHistory(models.Model):
    prompt = models.TextField()
    answer = models.TextField()
    tool = models.CharField(max_length=200, blank=True)
    dibuat = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.prompt
