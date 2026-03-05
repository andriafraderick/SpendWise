from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.Model):
    CATEGORY_TYPES = [
        ('expense', 'Expense'),
        ('income', 'Income'),
    ]
    ICONS = [
        ('🍔', 'Food'), ('🚗', 'Transport'), ('🏠', 'Housing'),
        ('💊', 'Health'), ('🎮', 'Entertainment'), ('👗', 'Shopping'),
        ('📚', 'Education'), ('✈️', 'Travel'), ('💼', 'Business'),
        ('💰', 'Salary'), ('📈', 'Investment'), ('🎁', 'Gift'), ('⚡', 'Utilities'), ('📱', 'Tech'), ('🐾', 'Pets'),
    ]
    COLOR_CHOICES = [
        ('#FF6B6B', 'Coral Red'), ('#4ECDC4', 'Teal'), ('#45B7D1', 'Sky Blue'),
        ('#96CEB4', 'Sage'), ('#FFEAA7', 'Yellow'), ('#DDA0DD', 'Plum'),
        ('#98D8C8', 'Mint'), ('#F7DC6F', 'Gold'), ('#BB8FCE', 'Lavender'),
        ('#85C1E9', 'Light Blue'), ('#F8C471', 'Orange'), ('#82E0AA', 'Green'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=10, choices=CATEGORY_TYPES, default='expense')
    icon = models.CharField(max_length=10, default='💰')
    color = models.CharField(max_length=7, default='#FF6B6B')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'
        unique_together = ['user', 'name', 'category_type']

    def __str__(self):
        return f"{self.icon} {self.name}"


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('expense', 'Expense'),
        ('income', 'Income'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.amount}"


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    month = models.IntegerField()
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'category', 'month', 'year']

    def __str__(self):
        return f"{self.category.name} - {self.month}/{self.year}: {self.amount}"

    def spent_amount(self):
        return self.category.transactions.filter(
            user=self.user,
            transaction_type='expense',
            date__month=self.month,
            date__year=self.year
        ).aggregate(total=models.Sum('amount'))['total'] or 0

    def remaining(self):
        return float(self.amount) - float(self.spent_amount())

    def percentage_used(self):
        if float(self.amount) == 0:
            return 0
        return min(100, (float(self.spent_amount()) / float(self.amount)) * 100)
