import json
import xml.etree.ElementTree as ET
from enum import Enum
from typing import List, Dict, Tuple, Optional


class BreweryError(Exception):
    """Базовое исключение предметной области пивоварни."""
    pass


class IngredientError(BreweryError):
    """Ошибка, связанная с ингредиентами."""
    pass


class OrderError(BreweryError):
    """Ошибка, связанная с заказами."""
    pass


class StorageError(BreweryError):
    """Ошибка склада/кассы."""
    pass


class PersistenceError(BreweryError):
    """Ошибка сохранения/загрузки данных."""
    pass


# 1. Базовый класс для именованных сущностей

class NamedEntity:
    def __init__(self, name: str):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя должно быть непустой строкой.")
        self.name = name

    def __str__(self) -> str:
        return self.name


# 2. Ингредиент

class Ingredient(NamedEntity):
    def __init__(self, name: str, quantity_kg: float):
        super().__init__(name)
        if quantity_kg < 0:
            raise IngredientError(f"Количество ингредиента '{name}' не может быть отрицательным.")
        self.quantity_kg = float(quantity_kg)

    def use(self, amount: float) -> bool:
        if amount < 0:
            raise IngredientError("Списать отрицательное количество ингредиента нельзя.")
        if self.quantity_kg >= amount:
            self.quantity_kg -= amount
            return True
        return False

    def get_quantity(self) -> float:
        return self.quantity_kg


# 3. Этап варки

class BrewingStep(NamedEntity):
    def __init__(self, name: str, duration_minutes: int):
        super().__init__(name)
        if duration_minutes < 0:
            raise BreweryError(f"Длительность этапа '{name}' не может быть отрицательной.")
        self.duration_minutes = int(duration_minutes)
        self.requirements: List[Tuple[Ingredient, float]] = []

    def add_requirement(self, ingredient: Ingredient, amount_kg: float) -> None:
        if not isinstance(ingredient, Ingredient):
            raise IngredientError("Требование должно ссылаться на объект Ingredient.")
        if amount_kg <= 0:
            raise IngredientError("Количество ингредиента должно быть положительным.")
        self.requirements.append((ingredient, float(amount_kg)))

    def get_requirements(self) -> List[Tuple[Ingredient, float]]:
        return self.requirements


# 4. Рецепт пива

class BeerRecipe(NamedEntity):
    def __init__(self, name: str, abv_target: float, ibu_target: int, srm_target: int):
        super().__init__(name)
        if abv_target < 0:
            raise BreweryError("Целевой ABV не может быть отрицательным.")
        self.abv_target = float(abv_target)
        self.ibu_target = int(ibu_target)
        self.srm_target = int(srm_target)
        self.steps: List[BrewingStep] = []

    def add_step(self, step: BrewingStep) -> None:
        if not isinstance(step, BrewingStep):
            raise BreweryError("Рецепт может содержать только этапы BrewingStep.")
        self.steps.append(step)

    def get_steps(self) -> List[BrewingStep]:
        return self.steps


# 5. Сорт пива

class BeerStyle(NamedEntity):
    def __init__(self, name: str, abv: float, ibu: int, srm: int, price_per_liter: float):
        super().__init__(name)
        if abv < 0 or ibu < 0 or srm < 0:
            raise BreweryError("Характеристики сорта не могут быть отрицательными.")
        if price_per_liter <= 0:
            raise BreweryError("Цена за литр должна быть положительной.")
        self.abv = float(abv)
        self.ibu = int(ibu)
        self.srm = int(srm)
        self.price_per_liter = float(price_per_liter)


# 6. Склад пивоварни

class Warehouse(NamedEntity):
    def __init__(self, name: str):
        super().__init__(name)
        self.ingredients: List[Ingredient] = []
        self.beer_stock: Dict[BeerStyle, int] = {}

    def add_ingredient(self, ingredient: Ingredient) -> None:
        if not isinstance(ingredient, Ingredient):
            raise IngredientError("На склад можно добавлять только Ingredient.")
        self.ingredients.append(ingredient)

    def add_beer(self, style: BeerStyle, liters: int) -> None:
        if liters < 0:
            raise StorageError("Количество добавляемого пива не может быть отрицательным.")
        self.beer_stock[style] = self.beer_stock.get(style, 0) + liters

    def get_beer_stock(self, style: BeerStyle) -> int:
        return self.beer_stock.get(style, 0)

    def consume_beer(self, style: BeerStyle, liters: int) -> bool:
        if liters < 0:
            raise StorageError("Списать отрицательное количество пива нельзя.")
        current = self.beer_stock.get(style, 0)
        if current >= liters:
            self.beer_stock[style] = current - liters
            return True
        return False


# 7. Клиент

class Customer(NamedEntity):
    def __init__(self, name: str, phone: str):
        super().__init__(name)
        if not phone:
            raise ValueError("Телефон клиента не может быть пустым.")
        self.phone = phone


# 8. Статус заказа

class OrderStatus(Enum):
    CREATED = "Created"
    IN_PROGRESS = "InProgress"
    READY = "Ready"
    SERVED = "Served"
    CANCELLED = "Cancelled"


# 9. Заказ клиента

class Order(NamedEntity):
    def __init__(self, order_id: str, customer: Customer):
        super().__init__(order_id)
        if not isinstance(customer, Customer):
            raise OrderError("Заказ должен быть привязан к Customer.")
        self.customer = customer
        self.items: List[Tuple[BeerStyle, int]] = []
        self.status = OrderStatus.CREATED
        self.total_price: float = 0.0

    def add_item(self, style: BeerStyle, liters: int) -> None:
        if not isinstance(style, BeerStyle):
            raise OrderError("Позиция заказа должна ссылаться на BeerStyle.")
        if liters <= 0:
            raise OrderError("Количество литров в позиции заказа должно быть положительным.")
        self.items.append((style, liters))
        self.total_price += style.price_per_liter * liters

    def get_total(self) -> float:
        return self.total_price

    def set_status(self, status: OrderStatus) -> None:
        if not isinstance(status, OrderStatus):
            raise OrderError("Некорректный статус заказа.")
        self.status = status


# 10. Касса

class CashRegister(NamedEntity):
    def __init__(self, name: str):
        super().__init__(name)
        self.revenue: float = 0.0

    def process_payment(self, amount_paid: float, required: float) -> bool:
        if amount_paid < 0 or required < 0:
            raise StorageError("Сумма платежа не может быть отрицательной.")
        if amount_paid >= required:
            self.revenue += required
            return True
        return False

    def get_revenue(self) -> float:
        return self.revenue


# 11. Сотрудник

class Employee(NamedEntity):
    def __init__(self, name: str):
        super().__init__(name)
        self.handled_orders: List[Order] = []

    def handle_order(self, order: Order) -> None:
        if not isinstance(order, Order):
            raise OrderError("Сотрудник может обрабатывать только Order.")
        self.handled_orders.append(order)

    def get_handled_count(self) -> int:
        return len(self.handled_orders)


# 12. История продаж

class SalesHistory:
    def __init__(self):
        self.records: List[dict] = []

    def add_record(self, order_id: str, customer_name: str, amount: float, status: OrderStatus) -> None:
        self.records.append({
            "order_id": order_id,
            "customer_name": customer_name,
            "amount": float(amount),
            "status": status.value
        })

    def print_summary(self) -> None:
        print("=== История продаж ===")
        for r in self.records:
            print(f"Заказ: {r['order_id']}, "
                  f"Клиент: {r['customer_name']}, "
                  f"Сумма: {r['amount']:.2f}, "
                  f"Статус: {r['status']}")


# Пивоварня

class Brewery(NamedEntity):
    def __init__(self, name: str, warehouse: Warehouse, cash: CashRegister):
        super().__init__(name)
        if not isinstance(warehouse, Warehouse):
            raise BreweryError("Пивоварня должна иметь Warehouse.")
        if not isinstance(cash, CashRegister):
            raise BreweryError("Пивоварня должна иметь CashRegister.")
        self.warehouse = warehouse
        self.cash = cash
        self.employees: List[Employee] = []
        self.history = SalesHistory()
        # Справочники для сериализации
        self.styles: List[BeerStyle] = []
        self.recipes: List[BeerRecipe] = []
        self.customers: List[Customer] = []
        self.orders: List[Order] = []

    def add_employee(self, employee: Employee) -> None:
        if not isinstance(employee, Employee):
            raise BreweryError("В список сотрудников можно добавлять только Employee.")
        self.employees.append(employee)

    def get_available_employee(self) -> Optional[Employee]:
        return self.employees[0] if self.employees else None

    def fulfill_order(self, order: Order) -> bool:
        try:
            if not order or order.status != OrderStatus.CREATED:
                raise OrderError(f"Заказ '{getattr(order, 'name', '?')}' нельзя обработать.")
            for style, liters in order.items:
                if self.warehouse.get_beer_stock(style) < liters:
                    raise StorageError(f"Недостаточно пива '{style.name}' на складе.")
            for style, liters in order.items:
                if not self.warehouse.consume_beer(style, liters):
                    raise StorageError(f"Не удалось списать пиво '{style.name}'.")
            order.set_status(OrderStatus.READY)

            emp = self.get_available_employee()
            if emp is None:
                order.set_status(OrderStatus.CANCELLED)
                raise BreweryError("Нет доступных сотрудников для обслуживания заказа.")

            emp.handle_order(order)
            order.set_status(OrderStatus.SERVED)

            self.history.add_record(
                order.name, order.customer.name, order.get_total(), order.status
            )

            paid = order.get_total() * 1.1
            if not self.cash.process_payment(paid, order.get_total()):
                order.set_status(OrderStatus.CANCELLED)
                raise StorageError("Оплата не прошла.")
            return True
        except BreweryError as e:
            print(f"[Ошибка обработки заказа] {e}")
            return False
        except Exception as e:  # страховка от непредвиденных ошибок
            print(f"[Непредвиденная ошибка] {type(e).__name__}: {e}")
            return False

    def report(self) -> None:
        print(f"Пивоварня: {self.name}")
        print(f"Выручка кассы: {self.cash.get_revenue():.2f}")
        self.history.print_summary()



# JSON

def brewery_to_dict(brewery: Brewery) -> dict:
    return {
        "brewery": {
            "name": brewery.name,
            "warehouse": {
                "name": brewery.warehouse.name,
                "ingredients": [
                    {"name": i.name, "quantity_kg": i.quantity_kg}
                    for i in brewery.warehouse.ingredients
                ],
                "beer_stock": [
                    {"style": s.name, "liters": qty}
                    for s, qty in brewery.warehouse.beer_stock.items()
                ],
            },
            "styles": [
                {"name": s.name, "abv": s.abv, "ibu": s.ibu,
                 "srm": s.srm, "price_per_liter": s.price_per_liter}
                for s in brewery.styles
            ],
            "recipes": [
                {
                    "name": r.name,
                    "abv_target": r.abv_target,
                    "ibu_target": r.ibu_target,
                    "srm_target": r.srm_target,
                    "steps": [
                        {
                            "name": st.name,
                            "duration_minutes": st.duration_minutes,
                            "requirements": [
                                {"ingredient": ing.name, "amount_kg": amt}
                                for ing, amt in st.get_requirements()
                            ],
                        }
                        for st in r.steps
                    ],
                }
                for r in brewery.recipes
            ],
            "cash": {"name": brewery.cash.name, "revenue": brewery.cash.revenue},
            "employees": [{"name": e.name} for e in brewery.employees],
            "customers": [
                {"name": c.name, "phone": c.phone} for c in brewery.customers
            ],
            "orders": [
                {
                    "order_id": o.name,
                    "customer_name": o.customer.name,
                    "items": [{"style": st.name, "liters": qty} for st, qty in o.items],
                    "status": o.status.value,
                    "total_price": o.total_price,
                }
                for o in brewery.orders
            ],
            "sales_history": brewery.history.records,
        }
    }


def save_to_json(brewery: Brewery, filename: str) -> None:
    try:
        data = brewery_to_dict(brewery)
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[JSON] Данные сохранены в '{filename}'.")
    except (OSError, TypeError, ValueError) as e:
        raise PersistenceError(f"Не удалось сохранить JSON: {e}") from e


def _as_items(raw, expected_keys, field_name):
    """
    Приводит поле к списку словарей.
    Поддерживает:
      - list[dict]  (как пишет save_to_json)
      - dict        (старый/альтернативный формат: {"key": value, ...})
    Бросает PersistenceError с понятным сообщением при несоответствии.
    """
    if isinstance(raw, list):
        items = raw
    elif isinstance(raw, dict):
        # Превращаем {k: v} в список словарей; ключ кладём под имя из expected_keys[0]
        key_name = expected_keys[0]
        items = []
        for k, v in raw.items():
            if isinstance(v, dict):
                item = dict(v)
                item.setdefault(key_name, k)
            else:
                item = {key_name: k, expected_keys[1]: v}
            items.append(item)
    else:
        raise PersistenceError(
            f"Поле '{field_name}' должно быть списком или словарём, "
            f"получено {type(raw).__name__}"
        )

    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise PersistenceError(
                f"Элемент #{i} поля '{field_name}' должен быть словарём, "
                f"получено {type(item).__name__}: {item!r}"
            )
        for k in expected_keys:
            if k not in item:
                raise PersistenceError(
                    f"В элементе #{i} поля '{field_name}' нет ключа '{k}': {item!r}"
                )
    return items


def load_from_json(filename: str) -> Brewery:
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as e:
        raise PersistenceError(f"Файл '{filename}' не найден.") from e
    except json.JSONDecodeError as e:
        raise PersistenceError(f"Некорректный JSON в '{filename}': {e}") from e
    except OSError as e:
        raise PersistenceError(f"Ошибка чтения '{filename}': {e}") from e

    try:
        root = data["brewery"]
        wh_raw = root["warehouse"]

        # 1. Ингредиенты
        ingredients = {}
        for ing in _as_items(wh_raw["ingredients"], ("name", "quantity_kg"), "ingredients"):
            ingredients[ing["name"]] = Ingredient(ing["name"], ing["quantity_kg"])

        # 2. Склад
        wh = Warehouse(wh_raw["name"])
        for ing in ingredients.values():
            wh.add_ingredient(ing)

        # 3. Сорта
        styles = {}
        for s in _as_items(root["styles"], ("name", "abv"), "styles"):
            styles[s["name"]] = BeerStyle(
                s["name"], s["abv"], s["ibu"], s["srm"], s["price_per_liter"]
            )

        # 4. Пиво на складе (устойчиво к dict и list)
        for item in _as_items(wh_raw["beer_stock"], ("style", "liters"), "beer_stock"):
            style_name = item["style"]
            if style_name not in styles:
                raise PersistenceError(
                    f"Сорт '{style_name}' из beer_stock отсутствует в styles."
                )
            wh.add_beer(styles[style_name], int(item["liters"]))

        # 5. Касса
        cash = CashRegister(root["cash"]["name"])
        cash.revenue = float(root["cash"]["revenue"])

        # 6. Пивоварня
        brewery = Brewery(root["name"], wh, cash)
        brewery.styles = list(styles.values())

        # 7. Рецепты (список)
        for r in _as_items(root["recipes"], ("name", "steps"), "recipes"):
            recipe = BeerRecipe(r["name"], r["abv_target"], r["ibu_target"], r["srm_target"])
            for st in _as_items(r["steps"], ("name", "duration_minutes"), "recipe.steps"):
                step = BrewingStep(st["name"], st["duration_minutes"])
                for req in _as_items(
                    st["requirements"], ("ingredient", "amount_kg"), "step.requirements"
                ):
                    step.add_requirement(ingredients[req["ingredient"]], req["amount_kg"])
                recipe.add_step(step)
            brewery.recipes.append(recipe)

        # 8. Сотрудники (строки или словари)
        for e in _as_items(root["employees"], ("name",), "employees"):
            brewery.add_employee(Employee(e["name"]))

        # 9. Клиенты
        customers = {}
        for c in _as_items(root["customers"], ("name", "phone"), "customers"):
            customer = Customer(c["name"], c["phone"])
            customers[c["name"]] = customer
            brewery.customers.append(customer)

        # 10. Заказы
        for o in _as_items(root["orders"], ("order_id", "items"), "orders"):
            order = Order(o["order_id"], customers[o["customer_name"]])
            for it in _as_items(o["items"], ("style", "liters"), "order.items"):
                order.add_item(styles[it["style"]], int(it["liters"]))
            order.status = OrderStatus(o["status"])
            brewery.orders.append(order)

        # 11. История продаж
        brewery.history.records = list(root.get("sales_history", []))
        return brewery

    except PersistenceError:
        raise
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        raise PersistenceError(
            f"Структура JSON не соответствует ожидаемой: {type(e).__name__}: {e}"
        ) from e


# XML

def brewery_to_xml(brewery: Brewery) -> ET.ElementTree:
    root = ET.Element("brewery", name=brewery.name)

    wh = ET.SubElement(root, "warehouse", name=brewery.warehouse.name)
    ing_el = ET.SubElement(wh, "ingredients")
    for i in brewery.warehouse.ingredients:
        ET.SubElement(ing_el, "ingredient", name=i.name, quantity_kg=str(i.quantity_kg))
    stock_el = ET.SubElement(wh, "beer_stock")
    for s, qty in brewery.warehouse.beer_stock.items():
        ET.SubElement(stock_el, "item", style=s.name, liters=str(qty))

    styles_el = ET.SubElement(root, "styles")
    for s in brewery.styles:
        ET.SubElement(styles_el, "style", name=s.name, abv=str(s.abv),
                      ibu=str(s.ibu), srm=str(s.srm), price_per_liter=str(s.price_per_liter))

    recipes_el = ET.SubElement(root, "recipes")
    for r in brewery.recipes:
        r_el = ET.SubElement(recipes_el, "recipe", name=r.name,
                             abv_target=str(r.abv_target),
                             ibu_target=str(r.ibu_target),
                             srm_target=str(r.srm_target))
        for st in r.steps:
            st_el = ET.SubElement(r_el, "step", name=st.name,
                                  duration_minutes=str(st.duration_minutes))
            for ing, amt in st.get_requirements():
                ET.SubElement(st_el, "requirement",
                              ingredient=ing.name, amount_kg=str(amt))

    ET.SubElement(root, "cash", name=brewery.cash.name, revenue=str(brewery.cash.revenue))

    emp_el = ET.SubElement(root, "employees")
    for e in brewery.employees:
        ET.SubElement(emp_el, "employee", name=e.name)

    cust_el = ET.SubElement(root, "customers")
    for c in brewery.customers:
        ET.SubElement(cust_el, "customer", name=c.name, phone=c.phone)

    ord_el = ET.SubElement(root, "orders")
    for o in brewery.orders:
        o_el = ET.SubElement(ord_el, "order", order_id=o.name,
                             customer_name=o.customer.name,
                             status=o.status.value,
                             total_price=str(o.total_price))
        for st, qty in o.items:
            ET.SubElement(o_el, "item", style=st.name, liters=str(qty))

    hist_el = ET.SubElement(root, "sales_history")
    for rec in brewery.history.records:
        ET.SubElement(hist_el, "record",
                      order_id=str(rec["order_id"]),
                      customer_name=str(rec["customer_name"]),
                      amount=str(rec["amount"]),
                      status=str(rec["status"]))

    return ET.ElementTree(root)


def save_to_xml(brewery: Brewery, filename: str) -> None:
    try:
        tree = brewery_to_xml(brewery)
        ET.indent(tree, space="  ")  # Python 3.9+
        tree.write(filename, encoding="utf-8", xml_declaration=True)
        print(f"[XML] Данные сохранены в '{filename}'.")
    except (OSError, TypeError, ValueError) as e:
        raise PersistenceError(f"Не удалось сохранить XML: {e}") from e


def load_from_xml(filename: str) -> Brewery:
    try:
        tree = ET.parse(filename)
    except FileNotFoundError as e:
        raise PersistenceError(f"Файл '{filename}' не найден.") from e
    except ET.ParseError as e:
        raise PersistenceError(f"Некорректный XML в '{filename}': {e}") from e
    except OSError as e:
        raise PersistenceError(f"Ошибка чтения '{filename}': {e}") from e

    try:
        root = tree.getroot()
        wh_el = root.find("warehouse")
        ingredients = {}
        for ing in wh_el.find("ingredients").findall("ingredient"):
            ingredients[ing.get("name")] = Ingredient(
                ing.get("name"), float(ing.get("quantity_kg"))
            )
        wh = Warehouse(wh_el.get("name"))
        for ing in ingredients.values():
            wh.add_ingredient(ing)

        styles = {}
        for s in root.find("styles").findall("style"):
            styles[s.get("name")] = BeerStyle(
                s.get("name"), float(s.get("abv")), int(s.get("ibu")),
                int(s.get("srm")), float(s.get("price_per_liter"))
            )
        for item in wh_el.find("beer_stock").findall("item"):
            wh.add_beer(styles[item.get("style")], int(item.get("liters")))

        cash_el = root.find("cash")
        cash = CashRegister(cash_el.get("name"))
        cash.revenue = float(cash_el.get("revenue"))
        brewery = Brewery(root.get("name"), wh, cash)
        brewery.styles = list(styles.values())

        for r in root.find("recipes").findall("recipe"):
            recipe = BeerRecipe(r.get("name"), float(r.get("abv_target")),
                                int(r.get("ibu_target")), int(r.get("srm_target")))
            for st in r.findall("step"):
                step = BrewingStep(st.get("name"), int(st.get("duration_minutes")))
                for req in st.findall("requirement"):
                    step.add_requirement(ingredients[req.get("ingredient")],
                                         float(req.get("amount_kg")))
                recipe.add_step(step)
            brewery.recipes.append(recipe)

        for e in root.find("employees").findall("employee"):
            brewery.add_employee(Employee(e.get("name")))

        customers = {}
        for c in root.find("customers").findall("customer"):
            customer = Customer(c.get("name"), c.get("phone"))
            customers[c.get("name")] = customer
            brewery.customers.append(customer)

        for o in root.find("orders").findall("order"):
            order = Order(o.get("order_id"), customers[o.get("customer_name")])
            for it in o.findall("item"):
                order.add_item(styles[it.get("style")], int(it.get("liters")))
            order.status = OrderStatus(o.get("status"))
            brewery.orders.append(order)

        brewery.history.records = [
            {
                "order_id": rec.get("order_id"),
                "customer_name": rec.get("customer_name"),
                "amount": float(rec.get("amount")),
                "status": rec.get("status"),
            }
            for rec in root.find("sales_history").findall("record")
        ]
        return brewery
    except (AttributeError, KeyError, ValueError, TypeError) as e:
        raise PersistenceError(f"Структура XML не соответствует ожидаемой: {e}") from e


def main():
    try:
        # Ингредиенты
        malt = Ingredient("Солод светлый", 100.0)
        hops = Ingredient("Хмель", 20.0)
        yeast = Ingredient("Дрожжи", 5.0)

        # Этапы варки
        mash = BrewingStep("Затирание", 60)
        mash.add_requirement(malt, 50.0)
        boil = BrewingStep("Кипячение", 90)
        boil.add_requirement(hops, 2.0)
        ferment = BrewingStep("Брожение", 7200)
        ferment.add_requirement(yeast, 0.5)

        # Рецепт
        recipe_ipa = BeerRecipe("IPA-рецепт", 6.0, 60, 8)
        recipe_ipa.add_step(mash)
        recipe_ipa.add_step(boil)
        recipe_ipa.add_step(ferment)

        # Сорта
        ipa = BeerStyle("IPA", 6.0, 60, 8, 350.0)
        stout = BeerStyle("Stout", 5.5, 30, 40, 380.0)

        # Склад
        wh = Warehouse("Главный склад")
        wh.add_ingredient(malt)
        wh.add_ingredient(hops)
        wh.add_ingredient(yeast)
        wh.add_beer(ipa, 200)
        wh.add_beer(stout, 150)

        # Касса
        cash = CashRegister("Касса №1")

        # Пивоварня
        brewery = Brewery("CraftBrew Co.", wh, cash)
        brewery.styles = [ipa, stout]
        brewery.recipes = [recipe_ipa]

        # Сотрудники
        brewery.add_employee(Employee("Анна"))
        brewery.add_employee(Employee("Борис"))

        # Клиенты
        c1 = Customer("Иван", "+79990000001")
        c2 = Customer("Мария", "+79990000002")
        brewery.customers = [c1, c2]

        # Заказы
        o1 = Order("ORD-001", c1)
        o1.add_item(ipa, 2)
        o2 = Order("ORD-002", c2)
        o2.add_item(stout, 1)
        brewery.orders = [o1, o2]

        # Обслуживание
        for order in (o1, o2):
            if brewery.fulfill_order(order):
                print(f"Заказ {order.name} успешно выполнен.")
            else:
                print(f"Не удалось выполнить заказ {order.name}.")

        # Отчёт
        brewery.report()

        # Сохранение
        save_to_json(brewery, "brewery.json")
        save_to_xml(brewery, "brewery.xml")

        # Загрузка и проверка
        brewery_json = load_from_json("brewery.json")
        print(f"[JSON] Загружена пивоварня '{brewery_json.name}', "
              f"выручка: {brewery_json.cash.get_revenue():.2f}")

        brewery_xml = load_from_xml("brewery.xml")
        print(f"[XML] Загружена пивоварня '{brewery_xml.name}', "
              f"выручка: {brewery_xml.cash.get_revenue():.2f}")

    except BreweryError as e:
        print(f"[Ошибка предметной области] {e}")
    except (ValueError, TypeError, KeyError) as e:
        print(f"[Ошибка данных] {type(e).__name__}: {e}")
    except Exception as e:
        print(f"[Непредвиденная ошибка] {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()