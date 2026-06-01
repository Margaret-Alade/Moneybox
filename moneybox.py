import csv
from datetime import datetime, timedelta
from enum import Enum

class Category(Enum):
    WORK = "Работа"
    HEALTH = "Здоровье"
    FAMILY = "Семья"
    EDUCATION = "Образование"
    TRAVEL = "Путешествия"
    SHOPPING = "Покупки"
    OTHER = "Другое"
    
    def __str__(self):
        return self.value
    
goals = []
_next_id = 1

class Goal:
    def __init__(self, name, category: Category, total_amount):

        if not isinstance(category, Category):
            raise ValueError(f"\nЦель '{name}' не создана! Категория должна быть из списка Category, получено: {category}")
        
        global _next_id
        self.id = _next_id
        _next_id += 1
        self.name = name
        self.category = category
        self.status = "не выполнена"
        self.total_amount = float(total_amount)
        self.current_balance = 0
        self.created_at = datetime.now()
        self._half_notified = False

        goals.append({"id": self.id, "name" : self.name, "category" : self.category.value, 
                           "status" : self.status, "total_amount" : self.total_amount,
                            "current_balance" : self.current_balance})
        save_to_file()
        
    
    def increase_balance(self, amount):
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            raise ValueError("\nВведенная сумма должна быть числом!")
        if amount <= 0:
            raise ValueError("\nСумма должна быть положительной!")
        self.current_balance += amount

        if self.current_balance >= self.total_amount:
            self.status = "выполнено"
            if self.current_balance == self.total_amount:
                print(f"\nВы накопили сумму, которую планировали! Поздравляю! Вы достигли цели '{self.name}'(id №{self.id})!")
            else:
                print(f"\nВы накопили больше, чем планировали! Поздравляю! Вы достигли цели '{self.name}'(id №{self.id})!")
        for goal in goals:
            if goal["id"] == self.id:
                goal["current_balance"] = self.current_balance
                goal["status"] = self.status

        save_to_file()

        if self.current_balance >= self.total_amount / 2 and not self._half_notified:
            if self.current_balance < self.total_amount:
                self._half_notified = True
                self._notify_half_progress()

    def decrease_balance(self, amount):
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            raise ValueError("\nВведенная сумма должна быть числом!")
        if amount <= 0:
            raise ValueError("\nСумма должна быть положительной!")
        if self.current_balance - amount < 0:
            raise ValueError("\nВы не можете снять сумму больше, чем ваш баланс")
        self.current_balance -= amount
        
        if self.current_balance < self.total_amount and self.status == "выполнено":
            self.status = "не выполнена"
            print(f"\nВнимание! Цель '{self.name}'(id №{self.id}) снова активна (не выполнена).")
            self._half_notified = False

        for goal in goals:
            if goal["id"] == self.id:
                goal["current_balance"] = self.current_balance
                goal["status"] = self.status

        save_to_file()

    def _notify_half_progress(self):

        progress = self.view_progress()
        days_passed = (datetime.now() - self.created_at).days
        if days_passed == 0:
            days_passed = 1
        
        rate_per_day = self.current_balance / days_passed
        remaining_amount = self.total_amount - self.current_balance
        remaining_days = remaining_amount / rate_per_day
        completion_date = datetime.now() + timedelta(days=remaining_days)
        completion_date_str = completion_date.strftime("%d.%m.%Y")
        
        print(f"\nПоздравляю! Вы выполнили цель '{self.name}'(id №{self.id}) на {progress}%!")
        print(f"Накоплено: {self.current_balance} из {self.total_amount}")
        print(f"Средняя скорость: {rate_per_day:.2f} руб./день")
        print(f"Осталось накопить: {remaining_amount} руб.")
        print(f"При текущем темпе вы закончите цель: {completion_date_str}\n")
    
    def view_progress(self):
        percent = self.current_balance / self.total_amount * 100
        return round(percent, 2)
    
    def remove_goal(self):
        global goals
        goals = [goal for goal in goals if goal["id"] != self.id]
        print(f"\nЦель '{self.name}'(id №{self.id}) удалена")
        save_to_file()

def save_to_file():
    with open("goals.csv", "w", encoding="utf-8", newline="") as f:
        fieldnames = ["id", "name", "category", "status", "total_amount", "current_balance"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(goals)

def all_goals_progress():
    print("\n")
    for goal in goals:
        total = goal["total_amount"]
        current = goal["current_balance"]
        percent = (current / total) * 100
        print(f"Цель '{goal["name"]}'(id №{goal["id"]}) выполнена на {percent:.2f}%")

try: 
    goal_1 = Goal("Подарок маме", Category.FAMILY, 30000)
    goal_1.created_at = datetime.now() - timedelta(days=10)
    goal_1.increase_balance(10000)
    goal_1.increase_balance(5000)

    goal_2 = Goal("Отпуск в Турцию", Category.TRAVEL, 150000)
    goal_2.increase_balance(30000)
    print(f"Баланс по цели '{goal_2.name}'(id №{goal_2.id}): {goal_2.view_progress()}%")

    goal_3 = Goal("Macbook", Category.SHOPPING, 200000)
    goal_3.increase_balance(50000)
    goal_3.increase_balance(40550)
    goal_3.decrease_balance(15000)

    goal_4 = Goal("Микроволновка", Category.FAMILY, 15000)
    goal_4.increase_balance(16000)

    all_goals_progress()

    goal_4.remove_goal()

    all_goals_progress()
    
except ValueError as e:
    print(e)
except TypeError as e:
    print(e)



        
            



        


        
        
