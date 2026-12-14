# Лабораторная работа № 1 «ООП в Python. Обработка исключительных ситуаций. Форматы XML и JSON»

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Educational-green.svg)](#-лицензия)

---

## 📌 О проекте

Данный проект представляет собой выполнение лабораторной работы № 1 по теме «ООП в Python. Обработка исключительных ситуаций. Форматы XML и JSON».

**Тема работы:** Классы для предметной области крафтовой пивоварни.

Проект охватывает:
- проектирование иерархии классов;
- обработку встроенных и собственных исключений;
- сериализацию/десериализацию в JSON и XML;

---


## 🖥️ Используемые технологии

- язык программирования Python,
- диаграмма классов UML,
- форматы данных XML и JSON,
- система контроля версий Git.

---


## 🛠 Используемые инструменты

- интегрированная среда разработки для языка программирования Python (Visual Studio),
- сервис draw.io (https://app.diagrams.net/),
- текстовый редактор Notepad++,
- GitHub.


---

## 📂 Структура проекта

```
Beer.py
│
├── 🏛 Базовые классы
│   └── NamedEntity              именованная сущность
│
├── 🧱 Доменные сущности
│   ├── Ingredient               ингредиент
│   ├── BrewingStep              этап варки
│   ├── BeerRecipe               рецепт пива
│   ├── BeerStyle                сорт пива
│   ├── Warehouse                склад ингредиентов и готового пива
│   ├── Customer                 клиент
│   ├── Order                    заказ клиента
│   ├── CashRegister             касса
│   ├── Employee                 сотрудник
│   └── SalesHistory             журнал продаж
│
├── 🔢 Перечисления
│   └── OrderStatus              статусы заказа
│
├── 🏭 Управляющий объект
│   └── Brewery                  склад + касса + сотрудники + справочники
│
├── ⚠️ Исключения
│   └── BreweryError             базовое собственное исключение
│         ├── IngredientError
│         ├── OrderError
│         ├── StorageError
│         └── PersistenceError
│
├── 💾 Сериализация
│   ├── brewery_to_dict / save_to_json / load_from_json
│   └── brewery_to_xml  / save_to_xml  / load_from_xml
│
└── ▶️ main()
```

---

## 🖼️ UML-диаграмма

![UML-диаграмма](Beer.drawio.png) 
