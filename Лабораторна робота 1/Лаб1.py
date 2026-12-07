import os
import json
from datetime import datetime, date, time
from printer import print_tasks
FILE_NAME = "tasks.txt"


def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            content = file.read().strip()
        if not content:
            return []
        try:
            tasks = json.loads(content)
            for task in tasks:
                if "status" not in task:
                    task["status"] = "done" if task.get("done", False) else "not_done"
                if "deadline" not in task:
                    task["deadline"] = ""
                if task["status"] not in ("done", "not_done"):
                    task["status"] = "not_done"
                task["done"] = task["status"] == "done"
            return tasks
        except json.JSONDecodeError:
            tasks = []
            for line in content.splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("[✓]"):
                    text = line[3:].strip()
                    status = "done"
                elif line.startswith("[ ]"):
                    text = line[3:].strip()
                    status = "not_done"
                else:
                    text = line
                    status = "not_done"
                tasks.append({
                    "text": text,
                    "status": status,
                    "done": status == "done",
                    "deadline": ""
                })
            return tasks
    except OSError:
        print("Помилка читання файлу.")
        return []


def save_tasks(tasks):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)


def get_task_number(tasks):
    try:
        number = int(input("Введіть номер завдання: "))
        if number < 1 or number > len(tasks):
            print("Помилка: такого номера завдання немає.")
            return None
        return number - 1
    except ValueError:
        print("Помилка: номер повинен бути числом.")
        return None


def get_deadline():
    while True:
        value = input("До якого числа виконати завдання? (РРРР-ММ-ДД, Enter — без дедлайну): ").strip()
        if not value:
            return ""
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Неправильний формат дати.")


def add_task(tasks):
    print("Вводьте завдання через кому або по одному в рядку.")
    print("Порожній рядок завершує введення.")
    new_tasks = []
    while True:
        text = input("Нове завдання: ").strip()
        if not text:
            break
        for task_text in text.split(","):
            task_text = task_text.strip()
            if task_text:
                new_tasks.append(task_text)
    if not new_tasks:
        print("Завдання не додано.")
        return
    for task_text in new_tasks:
        print(f"\nЗавдання: {task_text}")
        deadline = get_deadline()
        tasks.append({
            "text": task_text,
            "status": "not_done",
            "done": False,
            "deadline": deadline
        })
    save_tasks(tasks)
    print(f"Успішно додано завдань: {len(new_tasks)}.")


def show_tasks(tasks, mode="all"):
    now = datetime.now()
    filtered = []
    for task in tasks:
        status = task.get("status", "not_done")
        deadline = task.get("deadline", "")
        if mode == "done" and status != "done":
            continue
        if mode == "overdue":
            if not deadline or status == "done":
                continue
            try:
                due = datetime.combine(date.fromisoformat(deadline), time(23, 59, 59))
                if due >= now:
                    continue
            except ValueError:
                continue
        filtered.append(task)
    if not filtered:
        print("Завдань у цій категорії немає.")
        return
    titles = {
        "all": "УСІ ЗАВДАННЯ",
        "done": "ВИКОНАНІ ЗАВДАННЯ",
        "overdue": "ПРОСТРОЧЕНІ ЗАВДАННЯ"
    }
    print(f"\n--- {titles[mode]} ---")
    for i, task in enumerate(filtered, start=1):
        if task.get("status") == "done":
            mark = "✓ Виконано"
        else:
            mark = "Не виконано"
        print(f"{i}. [{mark}] {task['text']}")
        print(f"   Дедлайн: {task.get('deadline') or 'не встановлено'}")


def edit_task(tasks):
    if not tasks:
        print("Список завдань порожній.")
        return
    show_tasks(tasks)
    index = get_task_number(tasks)
    if index is None:
        return
    new_text = input("Введіть новий текст: ").strip()
    if not new_text:
        print("Помилка: текст не може бути порожнім.")
        return
    tasks[index]["text"] = new_text
    save_tasks(tasks)
    print("Завдання успішно змінено.")


def delete_task(tasks):
    if not tasks:
        print("Список завдань порожній.")
        return
    show_tasks(tasks)
    index = get_task_number(tasks)
    if index is None:
        return
    deleted = tasks.pop(index)
    save_tasks(tasks)
    print(f"Завдання '{deleted['text']}' видалено.")


def done_task(tasks):
    if not tasks:
        print("Список завдань порожній.")
        return
    show_tasks(tasks)
    index = get_task_number(tasks)
    if index is None:
        return
    tasks[index]["status"] = "done"
    tasks[index]["done"] = True
    save_tasks(tasks)
    print("Завдання позначено як виконане.")


def set_deadline(tasks):
    if not tasks:
        print("Список завдань порожній.")
        return
    show_tasks(tasks)
    index = get_task_number(tasks)
    if index is None:
        return
    deadline = get_deadline()
    tasks[index]["deadline"] = deadline
    save_tasks(tasks)
    if deadline:
        print(f"Дедлайн встановлено: {deadline}")
    else:
        print("Дедлайн видалено.")


def clear_tasks(tasks):
    if not tasks:
        print("Список завдань уже порожній.")
        return
    answer = input("Видалити всі завдання? (так/ні): ").strip().lower()
    if answer == "так":
        tasks.clear()
        save_tasks(tasks)
        print("Усі завдання видалено.")
    else:
        print("Операцію скасовано.")


def show_help():
    print("""
Доступні команди:
add       - додати одне або кілька завдань
show      - показати всі завдання
completed - показати виконані завдання
done      - позначити завдання як виконане
deadline  - встановити або змінити дедлайн
overdue   - показати прострочені завдання
edit      - змінити текст завдання
delete    - видалити одне завдання
clear     - видалити всі завдання
print     - створити PDF-звіт із завданнями
help      - показати список команд
exit      - завершити програму
""")


def main():
    tasks = load_tasks()
    print("Напишіть 'help', щоб побачити які команди.")

    while True:
        command = input("\nTaskHub: ").strip().lower()

        if command == "add":
            add_task(tasks)
        elif command == "show":
            show_tasks(tasks, "all")
        elif command == "completed":
            show_tasks(tasks, "done")
        elif command == "done":
            done_task(tasks)
        elif command == "deadline":
            set_deadline(tasks)
        elif command == "overdue":
            show_tasks(tasks, "overdue")
        elif command == "edit":
            edit_task(tasks)
        elif command == "delete":
            delete_task(tasks)
        elif command == "clear":
            clear_tasks(tasks)
        elif command == "print":
            try:
                filename = print_tasks(tasks)
                print(f"PDF-звіт успішно створено: {filename}")
            except Exception as error:
                print(f"Помилка створення PDF: {error}")
        elif command == "help":
            show_help()
        elif command == "exit":
            print("Програму завершено.")
            break
        elif command == "":
            print("Помилка: введіть команду.")
        else:
            print("Невідома команда. Введіть 'help'.")


if __name__ == "__main__":
    main()
