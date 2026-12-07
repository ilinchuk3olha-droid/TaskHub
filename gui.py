
from datetime import datetime, date
import FreeSimpleGUI as sg
import core
from printer import print_tasks


def main():
    todos = core.load_tasks()
    selected_index = None

    def get_task_indexes(category):
        result = []

        for index, task in enumerate(todos):
            deadline = task.get("deadline", "")

            if category == "pending" and not task["done"]:
                if not deadline:
                    result.append(index)
                else:
                    try:
                        if date.fromisoformat(deadline) >= date.today():
                            result.append(index)
                    except ValueError:
                        result.append(index)

            elif category == "overdue" and not task["done"] and deadline:
                try:
                    if date.fromisoformat(deadline) < date.today():
                        result.append(index)
                except ValueError:
                    pass

            elif category == "done" and task["done"]:
                result.append(index)

        return result

    def show_tasks(category):
        result = []

        for index in get_task_indexes(category):
            task = todos[index]
            deadline = task.get("deadline", "")

            if deadline:
                result.append(f"{task['text']} | До: {deadline}")
            else:
                result.append(task["text"])

        return result

    def refresh_lists():
        window["pending"].update(values=show_tasks("pending"))
        window["overdue"].update(values=show_tasks("overdue"))
        window["done_list"].update(values=show_tasks("done"))

    def reset_form():
        nonlocal selected_index
        selected_index = None

        window["todo"].update("")
        window["deadline"].update("")

        window["add"].update(visible=True)
        window["edit"].update(visible=False)
        window["new"].update(visible=False)

        for key in ["pending", "overdue", "done_list"]:
            window[key].update(set_to_index=[])

    def validate_task(text, deadline):
        if not text.strip():
            sg.popup_error("Введіть назву завдання.")
            return False

        if deadline:
            try:
                datetime.strptime(deadline, "%Y-%m-%d")
            except ValueError:
                sg.popup_error(
                    "Неправильний формат дедлайну. "
                    "Використовуйте РРРР-ММ-ДД."
                )
                return False

        return True

    sg.theme("SystemDefault")

    layout = [
        [sg.Text("Твій простір для планування справ")],
        [sg.HorizontalSeparator()],

        [sg.Text("Назва завдання")],
        [sg.Input(key="todo", expand_x=True)],

        [sg.Text("Дедлайн (РРРР-ММ-ДД)")],
        [sg.Input(key="deadline", expand_x=True)],

        [
            sg.Button("＋ Додати", key="add"),
            sg.Button("Зберегти зміни", key="edit", visible=False),
            sg.Button("＋ Нове завдання", key="new", visible=False)
        ],

        [sg.HorizontalSeparator()],
        [sg.Text("Мої завдання", font=("Arial", 14, "bold"))],

        [
            sg.TabGroup(
                [[
                    sg.Tab(
                        "Треба зробити",
                        [[sg.Listbox(
                            values=show_tasks("pending"),
                            key="pending",
                            size=(55, 10),
                            select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                            enable_events=True,
                            expand_x=True
                        )]]
                    ),

                    sg.Tab(
                        "Протерміновані",
                        [[sg.Listbox(
                            values=show_tasks("overdue"),
                            key="overdue",
                            size=(55, 10),
                            select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                            enable_events=True,
                            expand_x=True
                        )]]
                    ),

                    sg.Tab(
                        "Виконані",
                        [[sg.Listbox(
                            values=show_tasks("done"),
                            key="done_list",
                            size=(55, 10),
                            select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                            enable_events=True,
                            expand_x=True
                        )]]
                    )
                ]],
                expand_x=True
            )
        ],

        [
            sg.Button("✓ Виконано", key="finish"),
            sg.Button("Видалити", key="delete"),
            sg.Button("Очистити всі", key="clear")
        ],

        [sg.HorizontalSeparator()],

        [
            sg.Button("📄 PDF-звіт", key="print"),
            sg.Button("Вихід", key="exit")
        ]
    ]

    window = sg.Window(
        "TaskHub",
        layout,
        size=(700, 800),
        resizable=True,
        finalize=True
    )

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, "exit"):
            break

        if event in ("pending", "overdue", "done_list"):
            indexes = window[event].get_indexes()

            if indexes:
                category = {
                    "pending": "pending",
                    "overdue": "overdue",
                    "done_list": "done"
                }[event]

                task_indexes = get_task_indexes(category)
                selected_index = task_indexes[indexes[0]]

                task = todos[selected_index]

                window["todo"].update(task["text"])
                window["deadline"].update(
                    task.get("deadline", "")
                )

                window["add"].update(visible=False)
                window["edit"].update(visible=True)
                window["new"].update(visible=True)

                for key in ["pending", "overdue", "done_list"]:
                    if key != event:
                        window[key].update(set_to_index=[])

        elif event == "new":
            reset_form()

        elif event == "add":
            text = values["todo"].strip()
            deadline = values["deadline"].strip()

            if not validate_task(text, deadline):
                continue

            core.add_todo(todos, text, deadline)

            refresh_lists()
            reset_form()

            sg.popup("Нове завдання додано!")

        elif event == "edit":
            if selected_index is None:
                sg.popup_error("Оберіть завдання для редагування.")
                continue

            text = values["todo"].strip()
            deadline = values["deadline"].strip()

            if not validate_task(text, deadline):
                continue

            todos[selected_index]["text"] = text
            todos[selected_index]["deadline"] = deadline

            core.save_tasks(todos)

            refresh_lists()
            reset_form()

            sg.popup("Завдання змінено!")

        elif event == "finish":
            if selected_index is None:
                sg.popup_error("Оберіть завдання.")
                continue

            core.complete_todo(todos, selected_index + 1)

            refresh_lists()
            reset_form()

        elif event == "delete":
            if selected_index is None:
                sg.popup_error("Оберіть завдання.")
                continue

            todos.pop(selected_index)
            core.save_tasks(todos)

            refresh_lists()
            reset_form()

        elif event == "clear":
            answer = sg.popup_yes_no("Видалити всі завдання?")

            if answer == "Yes":
                core.clear_todos(todos)

                refresh_lists()
                reset_form()

        elif event == "print":
            try:
                filename = print_tasks(todos)

                sg.popup(
                    "PDF-звіт успішно створено!",
                    f"Файл: {filename}"
                )

            except Exception as error:
                sg.popup_error(
                    f"Помилка створення PDF: {error}"
                )

    window.close()
    print("TaskHub закрито!")


if __name__ == "__main__":
    main()
