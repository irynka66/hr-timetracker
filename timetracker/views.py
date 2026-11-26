from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth import logout
from django.db.models import Sum
from .models import TimeLog

def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('/admin/login/?next=/')
        
    now = timezone.localtime(timezone.now())
    
    active_log = TimeLog.objects.filter(employee=request.user, clock_out_time__isnull=True).first()
    
    recent_logs = TimeLog.objects.filter(
        employee=request.user, 
        clock_out_time__isnull=False
    ).order_by('-clock_in_time')[:10]
    
    monthly_logs = TimeLog.objects.filter(
        employee=request.user,
        clock_in_time__year=now.year,
        clock_in_time__month=now.month,
        clock_out_time__isnull=False
    )
    monthly_hours = monthly_logs.aggregate(total=Sum('net_hours'))['total'] or 0.0
    monthly_shifts = monthly_logs.count()

    context = {
        'active_log': active_log,
        'recent_logs': recent_logs,
        'monthly_hours': round(monthly_hours, 2),
        'monthly_shifts': monthly_shifts,
    }
    return render(request, 'timetracker/dashboard.html', context)

def clock_in(request):
    if request.method == 'POST' and request.user.is_authenticated:
        if not TimeLog.objects.filter(employee=request.user, clock_out_time__isnull=True).exists():
            TimeLog.objects.create(employee=request.user)
    return redirect('dashboard')

def clock_out(request):
    if request.method == 'POST' and request.user.is_authenticated:
        active_log = TimeLog.objects.filter(employee=request.user, clock_out_time__isnull=True).first()
        if active_log:
            active_log.clock_out_time = timezone.now()
            
            total_time = active_log.clock_out_time - active_log.clock_in_time
            total_hours = total_time.total_seconds() / 3600
            
            if total_hours >= 6.0:
                active_log.net_hours = round(total_hours - 1.0, 2)
            else:
                active_log.net_hours = round(total_hours, 2)
                
            active_log.save()
            
    return redirect('dashboard')

def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('/admin/login/?next=/')