
import core

def get_all_todos():
    return core.load_tasks()

def create_todo(text, deadline=""):
    text = text.strip()
    if not text:
        raise ValueError("Введіть текст завдання.")
    todos = get_all_todos()
    core.add_todo(todos, text, deadline)

def finish_todo(number):
    todos = get_all_todos()
    return core.complete_todo(todos, number)

def update_todo(number, text):
    todos = get_all_todos()
    core.edit_todo(todos, number, text.strip())

def delete_todo(number):
    todos = get_all_todos()
    return core.delete_todo(todos, number)

def update_deadline(number, deadline):
    todos = get_all_todos()
    core.set_deadline(todos, number, deadline)
