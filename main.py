import sys
import logging
import os

# Настройка логирования для уровня Well-done
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)  # дублируем в консоль для отладки
    ]
)
logger = logging.getLogger("GameApp")

sys.stdout.reconfigure(encoding='utf-8')
from user_interface import GameUI
from notebook import Notebook

def main():
    logger.info("Приложение запущено")
    while True:
        print("\nГлавное меню")
        print("1. Начать игру")
        print("2. Записная книжка (Задача 4)")
        print("3. Выход")
        choice = input("Выбор: ").strip()
        
        if choice == "1":
            logger.info("Запуск игры")
            game = GameUI()
            game.start()
        elif choice == "2":
            logger.info("Открытие записной книжки")
            nb = Notebook()
            nb.menu()
        elif choice == "3":
            logger.info("Выход из приложения")
            break
        else:
            logger.warning(f"Неверный выбор в главном меню: {choice}")

if __name__ == "__main__":
    main()