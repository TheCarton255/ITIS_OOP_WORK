#ЧАСТЬ A: Предметы и быстрый закуп

class Item:
    def __init__(self, name, price, locked=False):
        self.name = name
        self.price = price
        self.locked = locked  # True = предмет стоит на замочке


class QuickBuyCart:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def remove(self, name):
        for item in self.items:
            if item.name.lower() == name.lower():
                self.items.remove(item)
                return

    def toggle_lock(self, name):
        for item in self.items:
            if item.name.lower() == name.lower():
                item.locked = not item.locked
                return

    def get_total(self):
        # Считаем только предметы, которые НЕ на замочке
        total = 0
        for item in self.items:
            if not item.locked:
                total += item.price
        return total


#ЧАСТЬ B: Скидки, форматтер цен и расчёт фарма

class Discount:
    def apply(self, amount):
        return amount


class PercentDiscount(Discount):
    def __init__(self, percent):
        self.percent = percent

    def apply(self, amount):
        return amount * (1 - self.percent / 100)


class FixedDiscount(Discount):
    def __init__(self, amount_off):
        self.amount_off = amount_off

    def apply(self, amount):
        result = amount - self.amount_off
        return result if result > 0 else 0


class PromoDiscount(Discount):
    def __init__(self, code):
        codes = {
            "GG": 10,
            "RAMPAGE": 20,
            "START": 5,
        }
        self.percent = codes.get(code.upper(), 0)

    def apply(self, amount):
        return amount * (1 - self.percent / 100)


class PriceFormatter:
    @staticmethod
    def format(amount):
        return f"{round(amount):,} золота".replace(",", " ")


class FarmCalculator:
    def __init__(self, gpm=0, passive_per_min=90):
        # Пассивное золото в Dota 2: ~90 в минуту (1 золото каждые 0.67 сек)
        self.gpm = gpm
        self.passive_per_min = passive_per_min

    def total_per_min(self):
        return self.gpm + self.passive_per_min

    def minutes_left(self, target_price, current_gold):
        need = target_price - current_gold
        if need <= 0:
            return 0
        speed = self.total_per_min()
        if speed <= 0:
            return None  # Если скорость 0, накопить невозможно
        return need / speed


#ОБЩАЯ ЧАСТЬ: Итоговый расчёт

class Checkout:
    def __init__(self, cart, discount=None):
        self.cart = cart
        self.discount = discount

    def get_final_price(self):
        total = self.cart.get_total()
        if self.discount is not None:
            return self.discount.apply(total)
        return total

    def show_summary(self):
        print("\n--- ИТОГ ЗАКУПА ---")
        for item in self.cart.items:
            status = " [ЗАМОЧЕК]" if item.locked else ""
            print(f"- {item.name}: {PriceFormatter.format(item.price)}{status}")

        base_price = self.cart.get_total()
        final_price = self.get_final_price()

        print(f"Сумма без скидки (без замочков): {PriceFormatter.format(base_price)}")
        print(f"Итого со скидкой: {PriceFormatter.format(final_price)}")


cart = QuickBuyCart()
cart.add(Item("Power Treads", 1400))
cart.add(Item("Blink Dagger", 2250))
cart.add(Item("Black King Bar", 4050, locked=True))
cart.add(Item("Daedalus", 5200, locked=True))

print("Текущий список быстрого закупа:")
for item in cart.items:
    status = " [ЗАМОЧЕК]" if item.locked else ""
    print(f"- {item.name}: {PriceFormatter.format(item.price)}{status}")

lock_name = input("\nНа какой предмет поставить/снять замочек? (Enter — пропустить): ").strip()
if lock_name:
    cart.toggle_lock(lock_name)

print("\nВыбери скидку: 1 - процент, 2 - фикс, 3 - промокод (GG / RAMPAGE / START), 0 - без скидки")
choice = input("Твой выбор: ").strip()

discount = None
if choice == "1":
    p = float(input("Сколько процентов скидки? "))
    discount = PercentDiscount(p)
elif choice == "2":
    f = float(input("На сколько золота скидка? "))
    discount = FixedDiscount(f)
elif choice == "3":
    code = input("Введи промокод: ")
    discount = PromoDiscount(code)

checkout = Checkout(cart, discount)
checkout.show_summary()

# Считаем, сколько ещё фармить
current_gold = float(input("\nСколько у тебя сейчас золота? "))
gpm_input = input("Активный фарм в минуту (нажми Enter, если 0): ").strip()
gpm = float(gpm_input) if gpm_input else 0

passive_input = input("Пассивное золото в минуту (нажми Enter, если 90): ").strip()
passive = float(passive_input) if passive_input else 90

farm = FarmCalculator(gpm, passive)
final_price = checkout.get_final_price()
mins = farm.minutes_left(final_price, current_gold)

if mins is None:
    print("При нулевой скорости фарма накопить не получится.")
elif mins == 0:
    print("Золота хватает, можно закупаться прямо сейчас!")
else:
    total_speed = farm.total_per_min()
    print(f"Примерно осталось копить: {mins:.1f} мин. (итого {total_speed:.0f}/мин: {gpm:.0f} фарм + {passive:.0f} пассивно)")
