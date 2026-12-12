from game_field import Swordsman, Spearman, Archer, Crossbowman, Knight, Raider

SYM_PLAIN = "·"
SYM_FOREST = "*"
SYM_MOUNTAIN = "^"
SYM_SPRING = "+"
SYM_TREASURE = "T"
SYM_TRAP = "X"
SYM_STONE = "O"


# Интерфейс ландшафта
class Landscape:
    """Базовый класс ландшафта — общий интерфейс для всех типов"""
    def can_pass(self, unit):
        """Можно ли юниту пройти через эту клетку"""
        return True

    def attack_modifier(self, unit):
        """Множитель атаки на этом ландшафте"""
        return 1.0

    def __str__(self):
        return SYM_PLAIN


class Plain(Landscape):
    """Равнина — обычный проход, без бонусов"""
    def __str__(self):
        return SYM_PLAIN


class Forest(Landscape):
    """Лес — снижает атаку до 80%"""
    def attack_modifier(self, unit):
        return 0.8

    def __str__(self):
        return SYM_FOREST


class Mountain(Landscape):
    """Горы — рыцарь не может пройти, атака снижается до 50%"""
    def can_pass(self, unit):
        return not isinstance(unit, Knight)

    def attack_modifier(self, unit):
        return 0.5

    def __str__(self):
        return SYM_MOUNTAIN


# Нейтральные объекты
class NeutralObject:
    """Базовый класс нейтрального объекта — общий интерфейс"""
    def interact(self, unit):
        """Взаимодействие юнита с объектом"""
        pass

    def __add__(self, unit):
        """Перегрузка оператора + (требование задания 2)"""
        self.interact(unit)
        return unit

    def __radd__(self, unit):
        """Обратная перегрузка + (когда юнит слева: u + obj)"""
        self.interact(unit)
        return unit

    def __str__(self):
        return "? "


class HealingSpring(NeutralObject):
    """Целебный источник — лечит на 30 HP"""
    def interact(self, unit):
        unit.hp = min(unit.max_hp, unit.hp + 30)
        print(f"{unit.name} восстановил 30 HP")

    def __str__(self):
        return SYM_SPRING


class TreasureChest(NeutralObject):
    """Сундук с сокровищами — +3 к атаке"""
    def interact(self, unit):
        unit.attack += 3
        print(f"{unit.name} нашел сундук, +3 к атаке")

    def __str__(self):
        return SYM_TREASURE


class Trap(NeutralObject):
    """Ловушка — наносит 20 урона"""
    def interact(self, unit):
        unit.take_damage(20)
        print(f"{unit.name} попал в ловушку, -20 HP")

    def __str__(self):
        return SYM_TRAP


class Stone(NeutralObject):
    """Камень — просто препятствие, ничего не даёт"""
    def interact(self, unit):
        print(f"{unit.name} обошел камень")

    def __str__(self):
        return SYM_STONE


# База
class Base:
    """База — создаёт юнитов, хранит их список и реагирует на их смерть"""
    def __init__(self, x, y, max_units=10):
        self.x = x
        self.y = y
        self.hp = 500
        self.max_units = max_units
        self.units = []
        self.resources = 100  # начальные ресурсы

    def create_unit(self, unit_type):
        """Создание юнита по названию типа.
        Поддерживает русские и английские названия."""
        creators = {
            "swordsman": Swordsman, "мечник": Swordsman, "М": Swordsman,
            "spearman": Spearman, "копейщик": Spearman, "К": Spearman,
            "archer": Archer, "лучник": Archer, "Л": Archer,
            "crossbowman": Crossbowman, "арбалетчик": Crossbowman, "А": Crossbowman,
            "knight": Knight, "рыцарь": Knight, "Р": Knight,
            "raider": Raider, "наездник": Raider, "Н": Raider
        }

        if unit_type not in creators:
            print(f"Неизвестный тип юнита: '{unit_type}'")
            return None

        unit_class = creators[unit_type]
        temp = unit_class()

        if len(self.units) >= self.max_units:
            print("Достигнут лимит юнитов на базе!")
            return None

        if self.resources < temp.cost:
            print(f"Недостаточно ресурсов! Нужно {temp.cost}, есть {self.resources}")
            return None

        u = unit_class()
        u.x, u.y = self.x, self.y
        self.units.append(u)
        self.resources -= u.cost
        print(f"Создан {u.name}. Осталось ресурсов: {self.resources}")
        return u

    def on_unit_died(self, unit):
        """Реакция на смерть юнита — удаление из списка базы"""
        if unit in self.units:
            self.units.remove(unit)
            print(f"{unit.name} удален из списка базы")

    def __len__(self):
        """Перегрузка len() — возвращает количество юнитов"""
        return len(self.units)

    def __getitem__(self, index):
        """Перегрузка [] — доступ к юниту по индексу"""
        if 0 <= index < len(self.units):
            return self.units[index]
        return None

    def __str__(self):
        return f"База [{self.x},{self.y}] HP:{self.hp} Юнитов:{len(self.units)}/{self.max_units} Ресурсы:{self.resources}"