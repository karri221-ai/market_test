from abc import ABC, abstractmethod


class ZeroQuantityError(Exception):
    """Товар с нулевым количеством."""

    def __init__(self, message: str = "Товар с нулевым количеством не может быть добавлен"):
        super().__init__(message)


class BaseProduct(ABC):
    """Шаблон для любого товара."""

    @classmethod
    @abstractmethod
    def new_product(cls, product_data: dict):
        pass

    @property
    @abstractmethod
    def price(self):
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass

    @abstractmethod
    def __add__(self, other):
        pass


class BaseEntity(ABC):
    """Шаблон для заказа и категории."""

    @abstractmethod
    def __str__(self) -> str:
        pass


class ReprMixin:
    """Печатает, от какого класса и с какими параметрами создан объект."""

    def __init__(self, *args, **kwargs):
        params = ", ".join([repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()])
        print(f"{self.__class__.__name__}({params})")
        super().__init__()


class Product(ReprMixin, BaseProduct):
    """Товар интернет-магазина."""

    def __init__(self, name: str, description: str, price: float, quantity: int):
        if quantity == 0:
            raise ValueError("Товар с нулевым количеством не может быть добавлен")
        super().__init__(name, description, price, quantity)
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    @classmethod
    def new_product(cls, product_data: dict, products: list["Product"] | None = None) -> "Product":
        if products:
            for product in products:
                if product.name == product_data["name"]:
                    product.quantity += product_data["quantity"]
                    product.price = max(product.price, product_data["price"])
                    return product
        return cls(**product_data)

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
        elif new_price < self.__price:
            answer = input("Цена понижается. Подтвердить? (y/n): ")
            if answer == "y":
                self.__price = new_price
        else:
            self.__price = new_price

    def __str__(self) -> str:
        price = self.price
        if float(price).is_integer():
            price = int(price)
        return f"{self.name}, {price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: "Product") -> float:
        if type(self) is not type(other):
            raise TypeError("Нельзя складывать товары разных классов")
        return self.price * self.quantity + other.price * other.quantity


class Smartphone(Product):
    """Смартфон."""

    def __init__(self, name: str, description: str, price: float, quantity: int,
                 efficiency: float, model: str, memory: int, color: str):
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Трава газонная."""

    def __init__(self, name: str, description: str, price: float, quantity: int,
                 country: str, germination_period: str, color: str):
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color


class Category(BaseEntity):
    """Категория товаров."""

    category_count = 0
    product_count = 0

    def __init__(self, name: str, description: str, products: list[Product]):
        self.name = name
        self.description = description
        self.__products = products

        Category.category_count += 1
        Category.product_count += len(products)

    def add_product(self, product: Product) -> None:
        if not isinstance(product, Product):
            raise TypeError("Можно добавлять только товары класса Product или его наследников")
        try:
            if product.quantity == 0:
                raise ZeroQuantityError()
        except ZeroQuantityError as e:
            print(e)
        else:
            self.__products.append(product)
            Category.product_count += 1
            print("Товар добавлен")
        finally:
            print("Обработка добавления товара завершена")

    @property
    def products(self) -> str:
        result = ""
        for product in self.__products:
            result += f"{product}\n"
        return result

    @property
    def get_products_list(self) -> list[Product]:
        return self.__products

    def __str__(self) -> str:
        total = 0
        for product in self.__products:
            total += product.quantity
        return f"{self.name}, количество продуктов: {total} шт."

    def middle_price(self) -> float:
        try:
            total = sum(product.price for product in self.__products)
            return total / len(self.__products)
        except ZeroDivisionError:
            return 0


class CategoryIterator:
    """Перебор товаров категории."""

    def __init__(self, category: Category):
        self.category = category
        self.index = 0

    def __iter__(self):
        self.index = 0
        return self

    def __next__(self) -> Product:
        if self.index < len(self.category.get_products_list):
            product = self.category.get_products_list[self.index]
            self.index += 1
            return product
        raise StopIteration


class Order(BaseEntity):
    """Заказ: один товар, количество и итоговая стоимость."""

    def __init__(self, product: Product, quantity: int):
        try:
            if product.quantity == 0:
                raise ZeroQuantityError()
            if quantity <= 0:
                raise ValueError("Количество должно быть положительным")
            if quantity > product.quantity:
                raise ValueError("Недостаточно товара на складе")
        except ZeroQuantityError as e:
            print(e)
            raise
        else:
            self.product = product
            self.quantity = quantity
            self.total_price = self.product.price * self.quantity
            self.product.quantity -= self.quantity
            print("Товар добавлен в заказ")
        finally:
            print("Обработка добавления товара завершена")

    def __str__(self) -> str:
        return (
            f"Заказ: {self.product.name}, "
            f"{self.quantity} шт., "
            f"итого {self.total_price} руб."
        )
