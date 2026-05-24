from django.db import models
from django.conf import settings


class Round(models.Model):
    STATUS_CHOICES = [
        ('open', '진행중'),
        ('drawn', '추첨완료'),
        ('closed', '마감'),
    ]
    round_number = models.PositiveIntegerField(unique=True)
    draw_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-round_number']

    def __str__(self):
        return f'{self.round_number}회차'


class WinningNumber(models.Model):
    round = models.OneToOneField(Round, on_delete=models.CASCADE, related_name='winning_number')
    num1 = models.IntegerField()
    num2 = models.IntegerField()
    num3 = models.IntegerField()
    num4 = models.IntegerField()
    num5 = models.IntegerField()
    num6 = models.IntegerField()
    bonus = models.IntegerField()

    def as_set(self):
        return {self.num1, self.num2, self.num3, self.num4, self.num5, self.num6}

    def __str__(self):
        return f'{self.round} 당첨번호'


class Ticket(models.Model):
    PURCHASE_CHOICES = [
        ('manual', '수동'),
        ('auto', '자동'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tickets')
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name='tickets')
    purchase_type = models.CharField(max_length=10, choices=PURCHASE_CHOICES)
    purchased_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.round} ({self.get_purchase_type_display()})'


class TicketLine(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='lines')
    num1 = models.IntegerField()
    num2 = models.IntegerField()
    num3 = models.IntegerField()
    num4 = models.IntegerField()
    num5 = models.IntegerField()
    num6 = models.IntegerField()
    rank = models.IntegerField(default=0)
    is_checked = models.BooleanField(default=False)

    def as_set(self):
        return {self.num1, self.num2, self.num3, self.num4, self.num5, self.num6}

    def as_list(self):
        return sorted([self.num1, self.num2, self.num3, self.num4, self.num5, self.num6])

    def __str__(self):
        return f'{self.ticket} - 라인'
