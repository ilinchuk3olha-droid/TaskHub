
import os
import json
import shutil
from datetime import datetime
from pathlib import Path

FILE_NAME = str(Path(__file__).resolve().parent / "todos.txt")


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
                task["done"] = task.get("done", False)
                task["deadline"] = task.get("deadline", "")
                task.pop("status", None)

            return tasks

        except json.JSONDecodeError:
            tasks = []

            for line in content.splitlines():
                line = line.strip()

                if not line:
                    continue

                done = line.startswith("[✓]")

                if line.startswith("[✓]") or line.startswith("[ ]"):
                    line = line[3:].strip()

                tasks.append({
                    "text": line,
                    "done": done,
                    "deadline": ""
                })

            return tasks

    except OSError:
        print("Помилка читання файлу.")
        return []


def save_tasks(tasks):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)


def add_todo(tasks, text, deadline=""):
    if not text:
        raise ValueError("Порожній текст")

    tasks.append({
        "text": text,
        "done": False,
        "deadline": deadline
    })

    save_tasks(tasks)


def edit_todo(tasks, number, new_text):
    if number < 1 or number > len(tasks):
        raise IndexError

    if not new_text:
        raise ValueError("Порожній текст")

    tasks[number - 1]["text"] = new_text
    save_tasks(tasks)


def complete_todo(tasks, number):
    if number < 1 or number > len(tasks):
        raise IndexError

    tasks[number - 1]["done"] = True
    save_tasks(tasks)

    return tasks[number - 1]["text"]


def count_todos(tasks):
    return len(tasks)


def clear_todos(tasks):
    tasks.clear()
    save_tasks(tasks)


def backup_todos(filepath=FILE_NAME):
    source = Path(filepath)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")

    backup = source.with_name(
        f"{source.stem}-backup-{timestamp}{source.suffix}"
    )

    shutil.copy2(source, backup)

    return backup


def delete_todo(tasks, number):
    if number < 1 or number > len(tasks):
        raise IndexError

    deleted = tasks.pop(number - 1)
    save_tasks(tasks)

    return deleted["text"]


def set_deadline(tasks, number, deadline):
    if number < 1 or number > len(tasks):
        raise IndexError

    tasks[number - 1]["deadline"] = deadline
    save_tasks(tasks)
