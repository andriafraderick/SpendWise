from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Q
from django.utils import timezone
from django.views.decorators.http import require_http_methods
import json
import calendar
from datetime import datetime, date
from .models import Transaction, Category, Budget


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    transactions = Transaction.objects.filter(
        user=request.user,
        date__month=month,
        date__year=year
    )

    total_income = transactions.filter(transaction_type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(transaction_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = float(total_income) - float(total_expense)

    recent_transactions = Transaction.objects.filter(user=request.user).select_related('category')[:8]

    # Category breakdown for expenses
    expense_by_category = transactions.filter(transaction_type='expense').values(
        'category__name', 'category__color', 'category__icon'
    ).annotate(total=Sum('amount')).order_by('-total')

    # Monthly trend (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        m = month - i
        y = year
        while m <= 0:
            m += 12
            y -= 1
        income = Transaction.objects.filter(
            user=request.user, transaction_type='income', date__month=m, date__year=y
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        expense = Transaction.objects.filter(
            user=request.user, transaction_type='expense', date__month=m, date__year=y
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        monthly_data.append({
            'month': calendar.month_abbr[m],
            'income': float(income),
            'expense': float(expense)
        })

    budgets = Budget.objects.filter(
        user=request.user, month=month, year=year
    ).select_related('category')

    months_list = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years_list = list(range(today.year - 2, today.year + 2))

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'recent_transactions': recent_transactions,
        'expense_by_category': list(expense_by_category),
        'monthly_data': json.dumps(monthly_data),
        'budgets': budgets,
        'current_month': month,
        'current_year': year,
        'months_list': months_list,
        'years_list': years_list,
        'month_name': calendar.month_name[month],
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def transactions(request):
    qs = Transaction.objects.filter(user=request.user).select_related('category')

    # Filters
    tx_type = request.GET.get('type', '')
    category_id = request.GET.get('category', '')
    search = request.GET.get('search', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')

    if tx_type:
        qs = qs.filter(transaction_type=tx_type)
    if category_id:
        qs = qs.filter(category_id=category_id)
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(notes__icontains=search))
    if date_from:
        qs = qs.filter(date__gte=date_from)
    if date_to:
        qs = qs.filter(date__lte=date_to)

    categories = Category.objects.filter(user=request.user)
    context = {
        'transactions': qs,
        'categories': categories,
        'filters': {'type': tx_type, 'category': category_id, 'search': search, 'date_from': date_from, 'date_to': date_to}
    }
    return render(request, 'tracker/transactions.html', context)


@login_required
def add_transaction(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        amount = request.POST.get('amount')
        tx_type = request.POST.get('transaction_type')
        category_id = request.POST.get('category')
        tx_date = request.POST.get('date')
        notes = request.POST.get('notes', '')

        category = None
        if category_id:
            category = get_object_or_404(Category, id=category_id, user=request.user)

        Transaction.objects.create(
            user=request.user,
            title=title,
            amount=amount,
            transaction_type=tx_type,
            category=category,
            date=tx_date,
            notes=notes
        )
        messages.success(request, f'Transaction "{title}" added successfully!')
        return redirect('transactions')

    categories = Category.objects.filter(user=request.user)
    return render(request, 'tracker/add_transaction.html', {
        'categories': categories,
        'today': date.today().isoformat()
    })


@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.title = request.POST.get('title')
        transaction.amount = request.POST.get('amount')
        transaction.transaction_type = request.POST.get('transaction_type')
        category_id = request.POST.get('category')
        transaction.category = get_object_or_404(Category, id=category_id, user=request.user) if category_id else None
        transaction.date = request.POST.get('date')
        transaction.notes = request.POST.get('notes', '')
        transaction.save()
        messages.success(request, 'Transaction updated!')
        return redirect('transactions')

    categories = Category.objects.filter(user=request.user)
    return render(request, 'tracker/edit_transaction.html', {'transaction': transaction, 'categories': categories})


@login_required
@require_http_methods(["POST"])
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    transaction.delete()
    messages.success(request, 'Transaction deleted.')
    return redirect('transactions')


@login_required
def categories(request):
    cats = Category.objects.filter(user=request.user)
    expense_cats = cats.filter(category_type='expense')
    income_cats = cats.filter(category_type='income')
    return render(request, 'tracker/categories.html', {
        'expense_cats': expense_cats,
        'income_cats': income_cats,
        'icon_choices': Category.ICONS,
        'color_choices': Category.COLOR_CHOICES,
    })


@login_required
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        cat_type = request.POST.get('category_type')
        icon = request.POST.get('icon', '💰')
        color = request.POST.get('color', '#FF6B6B')
        Category.objects.get_or_create(
            user=request.user, name=name, category_type=cat_type,
            defaults={'icon': icon, 'color': color}
        )
        messages.success(request, f'Category "{name}" created!')
    return redirect('categories')


@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('categories')


@login_required
def budgets_view(request):
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    if request.method == 'POST':
        category_id = request.POST.get('category')
        amount = request.POST.get('amount')
        b_month = int(request.POST.get('month', month))
        b_year = int(request.POST.get('year', year))
        category = get_object_or_404(Category, id=category_id, user=request.user)
        Budget.objects.update_or_create(
            user=request.user, category=category, month=b_month, year=b_year,
            defaults={'amount': amount}
        )
        messages.success(request, 'Budget saved!')
        return redirect(f'/budgets/?month={b_month}&year={b_year}')

    budgets = Budget.objects.filter(user=request.user, month=month, year=year).select_related('category')
    expense_cats = Category.objects.filter(user=request.user, category_type='expense')
    months_list = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years_list = list(range(today.year - 1, today.year + 2))

    return render(request, 'tracker/budgets.html', {
        'budgets': budgets,
        'expense_cats': expense_cats,
        'current_month': month,
        'current_year': year,
        'month_name': calendar.month_name[month],
        'months_list': months_list,
        'years_list': years_list,
    })


# ---- API Endpoints for Charts ----

@login_required
def api_monthly_trend(request):
    today = date.today()
    data = []
    for i in range(11, -1, -1):
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1
        income = Transaction.objects.filter(
            user=request.user, transaction_type='income', date__month=m, date__year=y
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        expense = Transaction.objects.filter(
            user=request.user, transaction_type='expense', date__month=m, date__year=y
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        data.append({'month': f"{calendar.month_abbr[m]} {y}", 'income': float(income), 'expense': float(expense)})
    return JsonResponse({'data': data})


@login_required
def api_category_breakdown(request):
    month = int(request.GET.get('month', date.today().month))
    year = int(request.GET.get('year', date.today().year))
    data = Transaction.objects.filter(
        user=request.user, transaction_type='expense', date__month=month, date__year=year
    ).values('category__name', 'category__color', 'category__icon').annotate(total=Sum('amount')).order_by('-total')
    return JsonResponse({'data': list(data)})


@login_required
def api_daily_spending(request):
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    days_in_month = calendar.monthrange(year, month)[1]
    daily = []
    for d in range(1, days_in_month + 1):
        amount = Transaction.objects.filter(
            user=request.user, transaction_type='expense',
            date=date(year, month, d)
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        daily.append({'day': d, 'amount': float(amount)})
    return JsonResponse({'data': daily})
