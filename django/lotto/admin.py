from django.contrib import admin
from .models import Round, WinningNumber, Ticket, TicketLine


@admin.register(Round)
class RoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'draw_date', 'status', 'created_at')
    list_filter = ('status',)
    ordering = ('-round_number',)


@admin.register(WinningNumber)
class WinningNumberAdmin(admin.ModelAdmin):
    list_display = ('round', 'num1', 'num2', 'num3', 'num4', 'num5', 'num6', 'bonus')


class TicketLineInline(admin.TabularInline):
    model = TicketLine
    extra = 0


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'round', 'purchase_type', 'purchased_at')
    list_filter = ('purchase_type', 'round')
    inlines = [TicketLineInline]


@admin.register(TicketLine)
class TicketLineAdmin(admin.ModelAdmin):
    list_display = ('id', 'ticket', 'num1', 'num2', 'num3', 'num4', 'num5', 'num6', 'rank', 'is_checked')
    list_filter = ('rank', 'is_checked')
