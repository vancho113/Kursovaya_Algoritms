import matplotlib.pyplot as plt
from enum import Enum
from typing import Optional, List, Dict, Tuple


class NodeType(Enum):
    NUMBER = "число"
    OPERATOR = "оператор"


class ExpressionNode:
    def __init__(self, value: str, node_type: NodeType = None):
        self.value = value
        self.left: Optional['ExpressionNode'] = None
        self.right: Optional['ExpressionNode'] = None

        if node_type:
            self.node_type = node_type
        else:
            try:
                float(value)
                self.node_type = NodeType.NUMBER
            except ValueError:
                self.node_type = NodeType.OPERATOR
    # Проверки
    def is_number(self):
        return self.node_type == NodeType.NUMBER

    def is_operator(self):
        return self.node_type == NodeType.OPERATOR

    def is_leaf(self):
        return self.left is None and self.right is None


class ExpressionParser:
    def __init__(self, expression: str):
        self.expression = expression.replace(" ", "") # игнорируем пробелы
        self.pos = 0
        self.tokens = []

    def tokenize(self): # конвертируем троку в список отдельных элементов
        self.tokens = []
        i = 0
        while i < len(self.expression):
            ch = self.expression[i]
            if ch.isdigit(): # если число
                num = ""
                while i < len(self.expression) and self.expression[i].isdigit():
                    num += self.expression[i]
                    i += 1
                self.tokens.append(num)
            elif ch in "+-*()^/": # если оператор
                self.tokens.append(ch)
                i += 1
            else:
                raise ValueError(f"Неизвестный символ: {ch}")

    def parse(self):
        if not self.expression: raise ValueError("Пустое выражение")
        self.tokenize()
        if not self.tokens: raise ValueError("Пусто")
        self.pos = 0
        res = self._parse_add_sub()
        if self.pos < len(self.tokens): raise ValueError("Лишние символы")
        return res

    def _parse_add_sub(self):
        left = self._parse_mul_div()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ["+", "-"]:
            op = self.tokens[self.pos]
            self.pos += 1
            node = ExpressionNode(op)
            node.left = left
            node.right = self._parse_mul_div()
            left = node
        return left

    def _parse_mul_div(self): # парсим умноэение/деление
        left = self._parse_power()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ["*", "/"]:
            op = self.tokens[self.pos]
            self.pos += 1
            node = ExpressionNode(op)
            node.left = left
            node.right = self._parse_power()
            left = node
        return left

    def _parse_power(self): # парсим возведение в степень
        left = self._parse_unary()
        if self.pos < len(self.tokens) and self.tokens[self.pos] == "^":
            op = self.tokens[self.pos]
            self.pos += 1
            node = ExpressionNode(op)
            node.left = left
            node.right = self._parse_power()  # Правая ассоциативность
            return node
        return left

    def _parse_unary(self): # парсим унарный минус
        if self.pos < len(self.tokens) and self.tokens[self.pos] == "-":
            self.pos += 1
            node = ExpressionNode("-")
            node.left = self._parse_unary()
            return node
        return self._parse_primary()

    def _parse_primary(self):
        if self.pos >= len(self.tokens): raise ValueError("Незаконченное выражение")
        token = self.tokens[self.pos]
        if token.isdigit():
            self.pos += 1
            return ExpressionNode(token, NodeType.NUMBER)
        if token == "(":
            self.pos += 1
            res = self._parse_add_sub()
            if self.pos >= len(self.tokens) or self.tokens[self.pos] != ")":
                raise ValueError("Нет закрывающей скобки")
            self.pos += 1
            return res
        raise ValueError(f"Ошибка: {token}")


class ExpressionEvaluator: # вычисляет ответ для выражения используя построенное дерево
    @staticmethod
    def evaluate(node):
        if node.is_number(): return int(node.value)
        if node.value == "-" and node.right is None: return -ExpressionEvaluator.evaluate(node.left)
        l = ExpressionEvaluator.evaluate(node.left)
        r = ExpressionEvaluator.evaluate(node.right)
        if node.value == "+": return l + r
        if node.value == "-": return l - r
        if node.value == "*": return l * r
        if node.value == "/":
            if r == 0: raise ValueError("Деление на ноль")
            return l / r
        if node.value == "^": return l ** r
        return 0


class ExpressionNotation: # выводит инфиксную префиксную и постфиксную запись
    @staticmethod
    def infix(node):
        if not node: return ""
        if node.is_number(): return node.value
        if node.value == "-" and not node.right: return f"-({ExpressionNotation.infix(node.left)})"
        l = ExpressionNotation.infix(node.left)
        r = ExpressionNotation.infix(node.right)
        if node.is_operator(): return f"({l}{node.value}{r})"
        return f"{l}{node.value}{r}"

    @staticmethod
    def prefix(node):
        if not node: return ""
        if node.is_number(): return node.value
        if node.value == "-" and not node.right: return f"- {ExpressionNotation.prefix(node.left)}"
        return f"{node.value} {ExpressionNotation.prefix(node.left)} {ExpressionNotation.prefix(node.right)}"

    @staticmethod
    def postfix(node):
        if not node: return ""
        if node.is_number(): return node.value
        if node.value == "-" and not node.right: return f"{ExpressionNotation.postfix(node.left)} -"
        return f"{ExpressionNotation.postfix(node.left)} {ExpressionNotation.postfix(node.right)} {node.value}"


class TreeStatistics: # собирает информацию по дереву, находит кол-во узлов, высоту и тд
    @staticmethod
    def get_stats(node):
        if not node: return 0, 0, 0, 0
        h_l, n_l, o_l, num_l = TreeStatistics.get_stats(node.left)
        h_r, n_r, o_r, num_r = TreeStatistics.get_stats(node.right)

        is_op = 1 if node.is_operator() else 0
        is_num = 1 if node.is_number() else 0

        return (1 + max(h_l, h_r),
                1 + n_l + n_r,
                is_op + o_l + o_r,
                is_num + num_l + num_r)

def get_node_positions(node, x=0, y=0, dx=1.0):    # Белый фон

    if node is None:
        return {}

    positions = {id(node): (node, x, y)}

    if node.left:
        positions.update(get_node_positions(node.left, x - dx, y - 1, dx / 2))
    if node.right:
        positions.update(get_node_positions(node.right, x + dx, y - 1, dx / 2))

    return positions

def show_tree_window(tree):
    # Вычисляем координаты
    positions = get_node_positions(tree, x=0, y=0, dx=2.0)
    plt.rcParams['toolbar'] = 'None'
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.canvas.manager.set_window_title("Визуализация дерева")
    ax.set_facecolor('white')     # Белый фон
    # Рисуем линии (ребра)
    for node_id, (node, x, y) in positions.items():
        if node.left:
            child_x = positions[id(node.left)][1]
            child_y = positions[id(node.left)][2]
            ax.plot([x, child_x], [y, child_y], color='black', linewidth=1, zorder=1)

        if node.right:
            child_x = positions[id(node.right)][1]
            child_y = positions[id(node.right)][2]
            ax.plot([x, child_x], [y, child_y], color='black', linewidth=1, zorder=1)

    # Рисуем узлы
    for node_id, (node, x, y) in positions.items():
        color = "#FFFFFF" if node.is_number() else "#FF0026"  # Зеленый для чисел, Розовый для операторов
        circle = plt.Circle((x, y), 0.25, color=color, ec='black', zorder=2)
        ax.add_patch(circle)
        ax.text(x, y, node.value, ha='center', va='center', fontweight='bold', zorder=3)

    # Настраиваем отображение
    ax.set_aspect('equal')
    ax.axis('off')  # Убираем оси, цифры и рамку графика

    all_x = [pos[1] for pos in positions.values()]
    all_y = [pos[2] for pos in positions.values()]
    margin = 1
    ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
    ax.set_ylim(min(all_y) - margin, max(all_y) + margin)
    plt.show()

def main():
    print("КАЛЬКУЛЯТОР ДЕРЕВА ВЫРАЖЕНИЙ")
    print("Введите выражение, например: (7+3)*2")

    while True:
        try:
            expr_str = input("\nВведите выражение. Для выхода нажмите \"0\": ").strip()
            if expr_str.lower() in ['0']:
                break;
            if not expr_str: continue

            # 1. Логика
            parser = ExpressionParser(expr_str)
            tree = parser.parse()
            result = ExpressionEvaluator.evaluate(tree)

            # 2. Вывод в консоль
            print(f"РЕЗУЛЬТАТ: {result}")
            print("НОТАЦИИ:")
            print(f"Инфиксная:   {ExpressionNotation.infix(tree)}")
            print(f"Префиксная:  {ExpressionNotation.prefix(tree)}")
            print(f"Постфиксная: {ExpressionNotation.postfix(tree)}")
            h, nodes, ops, nums = TreeStatistics.get_stats(tree)
            print("СТАТИСТИКА:")
            print(f"Высота: {h}, Узлов: {nodes}, Операторов: {ops}, Чисел: {nums}")

            # 3. Графическое окно
            show_tree_window(tree)

        except Exception as e:
            print(f"ОШИБКА: {e}")


if __name__ == "__main__":
    main()
