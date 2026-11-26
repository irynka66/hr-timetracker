from django.db import models
from django.contrib.auth.models import User

class TimeLog(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Співробітник")
    clock_in_time = models.DateTimeField(auto_now_add=True, verbose_name="Початок зміни")
    clock_out_time = models.DateTimeField(null=True, blank=True, verbose_name="Завершення зміни")
    net_hours = models.FloatField(null=True, blank=True, verbose_name="Чистий час (год)")

    def __str__(self):
        return f"{self.employee.username} - {self.clock_in_time.strftime('%Y-%m-%d')}"