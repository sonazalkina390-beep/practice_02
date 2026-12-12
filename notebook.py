import sys
sys.stdout.reconfigure(encoding='utf-8')

import json
import os

class Contact: # класс контакта
    def __init__(self, fio="", phone="", email="", birthday=""): # конструктор
        self.fio = fio # ФИО
        self.phone = phone # телефон
        self.email = email # почта
        self.birthday = birthday # день рождения

    def to_dict(self): # метод перевода в словарь
        return {"fio": self.fio, "phone": self.phone,
                "email": self.email, "birthday": self.birthday} # возвращаем словарь

    @staticmethod # статический метод
    def from_dict(d): # метод создания из словаря
        return Contact(d["fio"], d["phone"], d["email"], d["birthday"]) # возвращаем объект

    def __str__(self): # метод вывода
        return f"{self.fio} | Тел: {self.phone} | E-mail: {self.email} | ДР: {self.birthday}"


class Notebook: # класс записной книжки
    def __init__(self, filename="data/notebook.json"): # конструктор
        self.filename = filename # имя файла
        self.contacts = [] # список контактов
        os.makedirs(os.path.dirname(filename), exist_ok=True) # создаем папку data
        self.load() # загружаем данные при старте

    def add(self, contact): # метод добавления
        self.contacts.append(contact) # добавляем в список

    def delete(self, index): # метод удаления
        if 0 <= index < len(self.contacts): # проверяем индекс
            del self.contacts[index] # удаляем

    def edit(self, index, contact): # метод редактирования
        if 0 <= index < len(self.contacts): # проверяем индекс
            self.contacts[index] = contact # заменяем

    def save(self): # метод сохранения
        data = [c.to_dict() for c in self.contacts] # переводим в словари
        with open(self.filename, "w", encoding="utf-8") as f: # открываем файл
            json.dump(data, f, ensure_ascii=False, indent=2) # записываем JSON

    def load(self): # метод загрузки
        if os.path.exists(self.filename): # если файл есть
            with open(self.filename, "r", encoding="utf-8") as f: # открываем файл
                data = json.load(f) # читаем JSON
                self.contacts = [Contact.from_dict(d) for d in data] # создаем объекты

    def show(self): # метод показа контактов
        for i, c in enumerate(self.contacts): # перебираем список
            print(f"{i+1}. {c}") # выводим номер и контакт

    def menu(self): 
        while True: 
            print("\n ЗАПИСНАЯ КНИЖКА ") 
            print("1. Показать контакты") 
            print("2. Добавить") 
            print("3. Удалить") 
            print("4. Изменить") 
            print("5. Сохранить и выйти") 
            c = input("Выбор: ") 
            if c == "1": 
                self.show() 
            elif c == "2": 
                fio = input("ФИО: ") # считываем ФИО
                phone = input("Телефон: ") # считываем телефон
                email = input("E-mail: ") # считываем почту
                birthday = input("День рождения: ") # считываем ДР
                self.add(Contact(fio, phone, email, birthday)) # создаем и добавляем
                self.save() 
            elif c == "3": 
                self.show() # показываем список
                idx = int(input("Номер для удаления: ")) - 1 # считываем номер
                self.delete(idx) # удаляем
                self.save() 
            elif c == "4": 
                self.show() # показываем список
                idx = int(input("Номер для изменения: ")) - 1 # считываем номер
                fio = input("ФИО: ") # считываем новое ФИО
                phone = input("Телефон: ") # считываем новый телефон
                email = input("E-mail: ") # считываем новую почту
                birthday = input("День рождения: ") # считываем новый ДР
                self.edit(idx, Contact(fio, phone, email, birthday)) # редактируем
                self.save() 
            elif c == "5": 
                self.save() 
                break 