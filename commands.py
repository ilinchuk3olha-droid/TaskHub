import core
import functions
from datetime import date
from printer import print_tasks

def do_add(tasks, argument):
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
        return True

    for task_text in new_tasks:
        print(f"\nЗавдання: {task_text}")
        deadline = functions.get_deadline()
        core.add_todo(tasks, task_text, deadline)

    print(f"Успішно додано завдань: {len(new_tasks)}.")
    return True


def do_show(tasks, argument):
    mode = argument if argument else "all"
    filtered = []

    for task in tasks:
        if mode == "done" and not task["done"]:
            continue

        if mode == "overdue":
            deadline = task.get("deadline", "")

            if not deadline or task["done"]:
                continue

            try:
                if date.fromisoformat(deadline) >= date.today():
                    continue
            except ValueError:
                continue

        filtered.append(task)

    if not filtered:
        print("Завдань у цій категорії немає.")
        return True

    titles = {
        "all": "УСІ ЗАВДАННЯ",
        "done": "ВИКОНАНІ ЗАВДАННЯ",
        "overdue": "ПРОСТРОЧЕНІ ЗАВДАННЯ"
    }

    print(f"\n--- {titles[mode]} ---")

    for i, task in enumerate(filtered, start=1):
        if task["done"]:
            mark = "✓ Виконано"
        else:
            mark = "Не виконано"

        print(f"{i}. [{mark}] {task['text']}")
        print(f"   Дедлайн: {task.get('deadline') or 'не встановлено'}")

    return True


def do_edit(tasks, argument):
    if not tasks:
        print("Список завдань порожній.")
        return True

    do_show(tasks, "")
    index = functions.get_task_number(tasks)

    if index is None:
        return True

    new_text = input("Введіть новий текст: ").strip()
    core.edit_todo(tasks, index + 1, new_text)

    print("Завдання успішно змінено.")
    return True


def do_delete(tasks, argument):
    if not tasks:
        print("Список завдань порожній.")
        return True

    do_show(tasks, "")
    index = functions.get_task_number(tasks)

    if index is None:
        return True

    deleted = tasks.pop(index)
    core.save_tasks(tasks)

    print(f"Завдання '{deleted['text']}' видалено.")
    return True


def do_done(tasks, argument):
    if not tasks:
        print("Список завдань порожній.")
        return True

    do_show(tasks, "")
    index = functions.get_task_number(tasks)

    if index is None:
        return True

    completed = core.complete_todo(tasks, index + 1)
    print(f'Виконано: "{completed}"')

    return True


def do_deadline(tasks, argument):
    if not tasks:
        print("Список завдань порожній.")
        return True

    do_show(tasks, "")
    index = functions.get_task_number(tasks)

    if index is None:
        return True

    deadline = functions.get_deadline()
    tasks[index]["deadline"] = deadline
    core.save_tasks(tasks)

    if deadline:
        print(f"Дедлайн встановлено: {deadline}")
    else:
        print("Дедлайн видалено.")

    return True


def do_clear(tasks, argument):
    if not tasks:
        print("Список завдань уже порожній.")
        return True

    answer = input("Видалити всі завдання? (так/ні): ").strip().lower()

    if answer == "так":
        core.clear_todos(tasks)
        print("Усі завдання видалено.")
    else:
        print("Операцію скасовано.")

    return True


def do_count(tasks, argument):
    print(f"Кількість завдань: {core.count_todos(tasks)}")
    return True


def do_backup(tasks, argument):
    backup_file = core.backup_todos()
    print(f"Резервну копію створено: {backup_file}")
    return True


def do_print(tasks, argument):
    try:
        filename = print_tasks(tasks)
        print(f"PDF-звіт успішно створено: {filename}")
    except Exception as error:
        print(f"Помилка створення PDF: {error}")

    return True


def do_help(tasks, argument):
    print("""
Доступні команди:
add       - додати завдання
show      - показати всі завдання
completed - показати виконані завдання
done      - позначити завдання як виконане
deadline  - встановити або змінити дедлайн
overdue   - показати прострочені завдання
edit      - змінити текст завдання
delete    - видалити одне завдання
clear     - видалити всі завдання
count     - порахувати завдання
backup    - створити резервну копію
print     - створити PDF-звіт із завданнями
help      - показати список команд
exit      - завершити програму
""")

    return True


def do_exit(tasks, argument):
    print("Програму завершено.")
    return False


COMMANDS = {
    "add": do_add,
    "show": do_show,
    "completed": lambda tasks, argument: do_show(tasks, "done"),
    "overdue": lambda tasks, argument: do_show(tasks, "overdue"),
    "done": do_done,
    "deadline": do_deadline,
    "edit": do_edit,
    "delete": do_delete,
    "clear": do_clear,
    "count": do_count,
    "backup": do_backup,
    "print": do_print,
    "help": do_help,
    "exit": do_exit
}


def dispatch(tasks, user_action):
    parts = user_action.strip().split(maxsplit=1)

    if not parts:
        print("Введіть команду.")
        return True

    command = parts[0]
    argument = parts[1] if len(parts) > 1 else ""

    handler = COMMANDS.get(command)

    if handler is None:
        print("Невідома команда. Введіть 'help'.")
        return True

    try:
        return handler(tasks, argument)
    except ValueError:
        print("Помилка введення даних.")
        return True
    except IndexError:
        print("Невірний номер завдання.")
        return True
