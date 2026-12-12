import copy
import random
import sys
import logging

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

logger = logging.getLogger(__name__)

# Цвета
C_RESET = "\033[0m"
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_CYAN = "\033[96m"
C_WHITE = "\033[97m"
C_GRAY = "\033[90m"

# Символы карты
SYM_PLAIN = "·"
SYM_FOREST = "*"
SYM_MOUNTAIN = "^"
SYM_BASE = "Б"
SYM_TREASURE = "T"
SYM_SPRING = "+"
SYM_TRAP = "X"
SYM_STONE = "O"


class Unit:
    """Базовый класс юнита с системой способностей"""
    def __init__(self, name, symbol, hp, armor, attack, move_range, cost):
        self.name = name
        self.symbol = symbol.upper()
        self.hp = hp
        self.max_hp = hp
        self.armor = armor
        self.base_armor = armor
        self.attack = attack
        self.base_attack = attack
        self.move_range = move_range
        self.base_move_range = move_range
        self.cost = cost
        self.x = 0
        self.y = 0
        self.alive = True
        self.buffs = []
        logger.info(f"Создан базовый юнит: {self.name}")

    def move(self, dx, dy, field_size):
        if not self.alive:
            return False
        if abs(dx) + abs(dy) > self.move_range:
            logger.warning(f"{self.name} пытается переместиться дальше своего радиуса")
            return False
        new_x, new_y = self.x + dx, self.y + dy
        if 0 <= new_x < field_size[0] and 0 <= new_y < field_size[1]:
            self.x, self.y = new_x, new_y
            logger.info(f"{self.name} переместился на ({self.x}, {self.y})")
            return True
        logger.warning(f"{self.name} пытается выйти за границы поля")
        return False

    def take_damage(self, damage):
        real_dmg = max(0, damage - self.armor)
        self.hp -= real_dmg
        logger.info(f"{self.name} получил {real_dmg} урона. Осталось HP: {self.hp}")
        if self.hp <= 0:
            self.alive = False
            logger.warning(f"{self.name} погиб!")

    def use_ability(self):
        print(f"{self.name} не имеет способностей")

    def clear_buffs(self):
        self.armor = self.base_armor
        self.attack = self.base_attack
        self.move_range = self.base_move_range
        self.buffs = []

    def __str__(self):
        status = "жив" if self.alive else "мертв"
        buff_info = f" Баффы: {', '.join(self.buffs)}" if self.buffs else ""
        return f"{self.name} [{status}] HP:{self.hp}/{self.max_hp} ATK:{self.attack} ARM:{self.armor} Pos:({self.x},{self.y}){buff_info}"


class Swordsman(Unit):
    def __init__(self):
        super().__init__("Мечник", "М", 100, 5, 15, 2, 10)

    def use_ability(self):
        self.attack += 10
        self.buffs.append("Ярость")
        logger.info(f"{self.name} активировал способность 'Ярость' (+10 ATK)")
        print(f"{self.name} впал в ярость! Атака +10 на 1 ход")


class Spearman(Unit):
    def __init__(self):
        super().__init__("Копейщик", "К", 80, 3, 12, 2, 8)

    def use_ability(self):
        self.armor += 5
        self.buffs.append("Щит")
        logger.info(f"{self.name} активировал способность 'Щит' (+5 ARM)")
        print(f"{self.name} поднял щит! Броня +5 на 1 ход")


class Archer(Unit):
    def __init__(self):
        super().__init__("Лучник", "Л", 70, 2, 18, 2, 12)

    def use_ability(self):
        self.move_range += 2
        self.buffs.append("Прицел")
        logger.info(f"{self.name} активировал способность 'Прицел' (+2 Move)")
        print(f"{self.name} прицелился! Дальность хода +2 на 1 ход")


class Crossbowman(Unit):
    def __init__(self):
        super().__init__("Арбалетчик", "А", 75, 4, 20, 1, 15)

    def use_ability(self):
        self.attack += 15
        self.buffs.append("Точный выстрел")
        logger.info(f"{self.name} активировал способность 'Точный выстрел' (+15 ATK)")
        print(f"{self.name} зарядил арбалет! Атака +15 на 1 ход")


class Knight(Unit):
    def __init__(self):
        super().__init__("Рыцарь", "Р", 130, 7, 18, 4, 20)

    def use_ability(self):
        self.move_range += 2
        self.buffs.append("Рывок")
        logger.info(f"{self.name} активировал способность 'Рывок' (+2 Move)")
        print(f"{self.name} совершает рывок! Дальность хода +2 на 1 ход")


class Raider(Unit):
    def __init__(self):
        super().__init__("Наездник", "Н", 90, 3, 14, 5, 14)

    def use_ability(self):
        self.armor += 10
        self.buffs.append("Уклонение")
        logger.info(f"{self.name} активировал способность 'Уклонение' (+10 ARM)")
        print(f"{self.name} уклоняется! Броня +10 на 1 ход")


class GameField:
    MAX_UNITS = 50

    def __init__(self, width=22, height=22):
        from base_landscape import Plain, Forest, Mountain, HealingSpring, TreasureChest, Trap, Stone
        self.width = width
        self.height = height
        self.units = []
        self.base = None
        self.landscape = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                r = random.random()
                if r < 0.5:
                    row.append(Plain())
                elif r < 0.75:
                    row.append(Forest())
                elif r < 0.9:
                    row.append(Mountain())
                else:
                    row.append(Plain())
            self.landscape.append(row)

        self.objects = {}
        obj_types = [HealingSpring(), TreasureChest(), Trap(), Stone()]
        for _ in range(12):
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            if (x, y) not in self.objects:
                self.objects[(x, y)] = random.choice(obj_types)
        logger.info(f"Игровое поле создано: {width}x{height}")

    def set_base(self, base):
        self.base = base
        base.x = 0
        base.y = 0
        logger.info(f"База установлена на ({base.x}, {base.y})")

    def add_unit(self, unit):
        if len(self.units) >= self.MAX_UNITS:
            logger.error("Достигнут лимит юнитов на поле!")
            print("Достигнут лимит юнитов на поле!")
            return False
        self.units.append(unit)
        logger.info(f"Юнит {unit.name} добавлен на поле")
        return True

    def remove_unit(self, unit):
        if unit in self.units:
            self.units.remove(unit)
            logger.info(f"Юнит {unit.name} удален с поля")
            return True
        return False

    def copy(self):
        return copy.deepcopy(self)

    def get_unit_at(self, x, y):
        for u in self.units:
            if u.x == x and u.y == y and u.alive:
                return u
        return None

    def get_object_at(self, x, y):
        return self.objects.get((x, y), None)

    def remove_object_at(self, x, y):
        if (x, y) in self.objects:
            del self.objects[(x, y)]
            logger.info(f"Объект на ({x}, {y}) удален")

    def draw(self):
        print(C_GRAY + "+" + "--" * self.width + "+" + C_RESET)
        for y in range(self.height):
            row = C_GRAY + "|" + C_RESET
            for x in range(self.width):
                cell_content = ""
                if self.base and self.base.x == x and self.base.y == y:
                    cell_content = C_WHITE + SYM_BASE + C_RESET
                elif self.get_unit_at(x, y):
                    u = self.get_unit_at(x, y)
                    cell_content = C_WHITE + u.symbol + C_RESET
                elif (x, y) in self.objects:
                    obj = self.objects[(x, y)]
                    sym = str(obj).strip()
                    if sym == SYM_TREASURE: color = C_YELLOW
                    elif sym == SYM_SPRING: color = C_CYAN
                    elif sym == SYM_TRAP: color = C_RED
                    else: color = C_YELLOW
                    cell_content = color + sym + C_RESET
                else:
                    land = self.landscape[y][x]
                    sym = str(land).strip()
                    if sym == SYM_FOREST: color = C_GREEN
                    elif sym == SYM_MOUNTAIN: color = C_RED
                    else: color = C_GREEN
                    cell_content = color + sym + C_RESET
                row += cell_content + " "
            print(row + C_GRAY + "|" + C_RESET)
        print(C_GRAY + "+" + "--" * self.width + "+" + C_RESET)