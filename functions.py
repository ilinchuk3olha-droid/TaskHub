
import os
import json
from datetime import datetime

FILEPATH = "data/todos.txt"


def get_todos(filepath=FILEPATH):
    if not os.path.exists(filepath):
        return []

    with open(filepath, "r", encoding="utf-8") as file:
        content = file.read()

    if not content.strip():
        return []

    return json.loads(content)


def write_todos(todos_arg, filepath=FILEPATH):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(todos_arg, file, ensure_ascii=False, indent=4)


def get_task_number(tasks):
    if not tasks:
        print("Список завдань порожній.")
        return None

    try:
        number = int(input("Введіть номер завдання: "))
    except ValueError:
        print("Потрібно ввести ціле число.")
        return None

    if number < 1 or number > len(tasks):
        print("Завдання з таким номером не існує.")
        return None

    return number - 1


def get_deadline():
    while True:
        deadline = input(
            "Введіть дедлайн (ДД.ММ.РРРР) або Enter, щоб пропустити: "
        ).strip()

        if not deadline:
            return ""

        try:
            datetime.strptime(deadline, "%d.%m.%Y")
            return deadline
        except ValueError:
            print("Неправильний формат дати. Спробуйте ще раз.")


if __name__ == "__main__":
    print("TaskHub")
    print(get_todos())
