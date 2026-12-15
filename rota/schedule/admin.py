from django.contrib import admin
from .models import Pup, G_pref, Overtime, Schedule, Staff, Block_Match, PupTotal, AssignedShift, Unavailable, Match, Shifts, Rota, Total
# Register your models here.

admin.site.register(Pup)
admin.site.register(G_pref)
admin.site.register(Schedule)
admin.site.register(Staff)
admin.site.register(Unavailable)
admin.site.register(Match)
admin.site.register(Rota)
admin.site.register(Total)
admin.site.register(Shifts)
admin.site.register(PupTotal)
admin.site.register(AssignedShift)
admin.site.register(Block_Match)
admin.site.register(Overtime)