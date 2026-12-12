from game_field import GameField, Swordsman, Spearman, Archer, Crossbowman, Knight, Raider
from base_landscape import Base, Stone
import json
import os


class GameUI:
    """Консольный интерфейс игры"""
    def __init__(self):
        self.field = GameField(22, 22)
        self.base = Base(0, 0, max_units=10)
        self.field.set_base(self.base)
        self.turn = 1

    def start(self):
        """Главное меню игры"""
        while True:
            print("\n" + "="*40)
            print(f"ХОД: {self.turn} | РЕСУРСЫ: {self.base.resources}")
            print("="*40)
            self.field.draw()
            
            print("\n1 - Управление базой")
            print("2 - Управление юнитом")
            print("3 - Загрузить игру")
            print("4 - Сохранить игру")
            print("5 - Закончить ход")
            print("6 - Новая игра")
            print("0 - Выход")
            choice = input("Выбор: ")
            
            if choice == "1": self.base_menu()
            elif choice == "2": self.unit_menu()
            elif choice == "3": self.load_game()
            elif choice == "4": self.save_game()
            elif choice == "5": self.end_turn()
            elif choice == "6": self.new_game()
            elif choice == "0": break

    def base_menu(self):
        """Меню управления базой"""
        while True:
            print("\n Управление базой ")
            print("1 - Состояние базы")
            print("2 - Состояние войска")
            print("3 - Создание юнита")
            print("0 - Назад")
            c = input("Выбор действия: ")
            
            if c == "1": print(f"\n{self.base}")
            elif c == "2": self.show_army()
            elif c == "3": self.create_unit_menu()
            elif c == "0": return

    def show_army(self):
        """Показать состояние войска"""
        print(f"\nЧисленность войска: {len(self.base.units)} ед.")
        types = {}
        for u in self.base.units:
            types[u.name] = types.get(u.name, 0) + 1
        for name, count in types.items():
            print(f"  {name}: {count}")

    def create_unit_menu(self):
        """Меню создания юнита"""
        print(f"\nОбщие ресурсы: {self.base.resources}")
        print("Доступные юниты:")
        print("1 - [М] Мечник (10) — Ярость: +10 ATK")
        print("2 - [К] Копейщик (8) — Щит: +5 ARM")
        print("3 - [Л] Лучник (12) — Прицел: +2 Move")
        print("4 - [А] Арбалетчик (15) — Точный выстрел: +15 ATK")
        print("5 - [Р] Рыцарь (20) — Рывок: +2 Move")
        print("6 - [Н] Наездник (14) — Уклонение: +10 ARM")
        print("0 - Назад")
        
        c = input("Выбор типа юнита: ")
        map_c = {"1":"М", "2":"К", "3":"Л", "4":"А", "5":"Р", "6":"Н"}
        
        if c in map_c:
            u = self.base.create_unit(map_c[c])
            if u: self.field.add_unit(u)
        elif c != "0": print("Неверный выбор")

    def unit_menu(self):
        """Меню управления юнитом — НОВЫЙ ИНТЕРФЕЙС"""
        alive = [u for u in self.base.units if u.alive]
        if not alive:
            print("Нет живых юнитов!")
            return
        
        print("\n Ваши юниты ")
        for i, u in enumerate(alive):
            print(f"{i+1}. {u}")
        
        try:
            idx = int(input("Номер юнита: ")) - 1
            u = alive[idx]
        except:
            print("Ошибка ввода")
            return
        
        while True:
            print(f"\nЮнит {u.symbol} готов к приказу!")
            print("1 - Перемещение")
            print("2 - Использование способности")
            print("3 - Взаимодействие с объектом")
            print("4 - Оставить юнита в покое")
            c = input("Выбор действия: ")
            
            if c == "1":
                # Перемещение
                try:
                    dx, dy = map(int, input("Введи dx dy (например, 1 0): ").split())
                    if u.move(dx, dy, (self.field.width, self.field.height)):
                        print(f"Переместился в ({u.x},{u.y})")
                    else:
                        print("Невозможно переместиться (слишком далеко или за границы)")
                except:
                    print("Ошибка ввода")
            
            elif c == "2":
                # Использование способности
                print(f"\nСпособность юнита {u.name}:")
                u.use_ability()
                print(f"Текущие характеристики: {u}")
            
            elif c == "3":
                # Взаимодействие с объектом
                obj = self.field.get_object_at(u.x, u.y)
                if obj:
                    u + obj  # перегрузка оператора +
                    if not isinstance(obj, Stone):
                        self.field.remove_object_at(u.x, u.y)
                        print("Объект использован и удалён")
                else:
                    print("Здесь пусто — нет объекта на этой клетке")
            
            elif c == "4":
                # Оставить юнита в покое — сброс баффов и выход
                u.clear_buffs()
                print(f"{u.name} отдыхает. Баффы сброшены.")
                return
            
            else:
                print("Неверный выбор")

    def end_turn(self):
        """Закончить ход — сброс баффов всех юнитов"""
        self.turn += 1
        self.base.resources += 20
        
        # Сброс баффов всех юнитов
        for u in self.base.units:
            u.clear_buffs()
        
        print(f"\nХод {self.turn}. +20 ресурсов. Всего: {self.base.resources}")
        print("Все баффы юнитов сброшены")

    def save_game(self):
        """Сохранить игру"""
        data = {"turn": self.turn, "res": self.base.resources, "units": []}
        for u in self.base.units:
            data["units"].append({"t": u.name, "hp": u.hp, "x": u.x, "y": u.y})
        with open("save.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("Сохранено!")

    def load_game(self):
        """Загрузить игру"""
        if not os.path.exists("save.json"):
            print("Нет сохранения!")
            return
        with open("save.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        self.turn = data["turn"]
        self.base.resources = data["res"]
        self.base.units = []
        self.field.units = []
        creators = {"Мечник": Swordsman, "Копейщик": Spearman, "Лучник": Archer, 
                    "Арбалетчик": Crossbowman, "Рыцарь": Knight, "Наездник": Raider}
        for ud in data["units"]:
            if ud["t"] in creators:
                u = creators[ud["t"]]()
                u.hp, u.x, u.y = ud["hp"], ud["x"], ud["y"]
                self.base.units.append(u)
                self.field.add_unit(u)
        print("Загружено!")

    def new_game(self):
        """Новая игра"""
        self.field = GameField(22, 22)
        self.base = Base(0, 0, max_units=10)
        self.field.set_base(self.base)
        self.turn = 1
        print("Новая игра!")