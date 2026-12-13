from django.contrib import admin

from .models import StrukItem, ChatHistory, Struk

admin.site.register(Struk)
admin.site.register(StrukItem)
admin.site.register(ChatHistory)
