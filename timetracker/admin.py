import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from .models import TimeLog

@admin.action(description="Експортувати обрані записи в CSV (Excel)")
def export_as_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="timelogs_report.csv"'
    response.write('\ufeff'.encode('utf8'))  # Для коректного відображення кирилиці в Excel

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Співробітник', 'Початок зміни', 'Завершення зміни', 'Чистий час (год)'])

    for log in queryset:
        start = timezone.localtime(log.clock_in_time).strftime('%d.%m.%Y %H:%M')
        end = timezone.localtime(log.clock_out_time).strftime('%d.%m.%Y %H:%M') if log.clock_out_time else 'Активна'
        writer.writerow([log.employee.username, start, end, log.net_hours or 0])

    return response

@admin.register(TimeLog)
class TimeLogAdmin(admin.ModelAdmin):
    list_display = ('employee', 'clock_in_time', 'clock_out_time', 'net_hours')
    list_filter = ('employee', 'clock_in_time')
    actions = [export_as_csv]