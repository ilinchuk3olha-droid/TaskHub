
from datetime import datetime, date
import FreeSimpleGUI as sg
import core
from printer import print_tasks


def parse_deadline(deadline):
    if not deadline:
        return None

    try:
        return datetime.strptime(deadline, "%Y-%m-%d").date()
    except ValueError:
        try:
            return datetime.strptime(deadline, "%d.%m.%Y").date()
        except ValueError:
            return None


def main():
    todos = core.load_tasks()
    selected_index = None

    background = "#F8F0F3"
    primary = "#AA5E7A"
    dark = "#49313D"
    white = "#FFFFFF"
    light_pink = "#EBD6DF"
    dark_pink = "#8C5268"

    def get_task_indexes(category):
        result = []

        for index, task in enumerate(todos):
            deadline = task.get("deadline", "")
            parsed_deadline = parse_deadline(deadline)

            if category == "all":
                result.append(index)

            elif category == "pending" and not task["done"]:
                if parsed_deadline is None or parsed_deadline >= date.today():
                    result.append(index)

            elif category == "overdue" and not task["done"] and deadline:
                if parsed_deadline is not None and parsed_deadline < date.today():
                    result.append(index)

            elif category == "done" and task["done"]:
                result.append(index)

        return result

    def show_tasks(category):
        result = []

        for index in get_task_indexes(category):
            task = todos[index]
            deadline = task.get("deadline", "")

            if task.get("done", False):
                mark = "✓"
            else:
                mark = "○"

            if deadline:
                result.append(f"{mark}  {task['text']}  |  До: {deadline}")
            else:
                result.append(f"{mark}  {task['text']}")

        return result

    def refresh_lists():
        window["all"].update(values=show_tasks("all"))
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

        for key in ["all", "pending", "overdue", "done_list"]:
            window[key].update(set_to_index=[])

    def validate_task(text, deadline):
        if not text.strip():
            sg.popup_error("Введіть назву завдання.")
            return False

        if deadline and parse_deadline(deadline) is None:
            sg.popup_error(
                "Неправильний формат дедлайну.\n"
                "Використовуйте РРРР-ММ-ДД або ДД.ММ.РРРР."
            )
            return False

        return True

    sg.theme("LightGrey1")

    list_style = {
        "size": (65, 12),
        "select_mode": sg.LISTBOX_SELECT_MODE_SINGLE,
        "enable_events": True,
        "expand_x": True,
        "background_color": white,
        "text_color": dark,
        "font": ("Arial", 11),
        "highlight_background_color": light_pink,
        "highlight_text_color": dark
    }

    layout = [
        [
            sg.Text(
                "TaskHub",
                font=("Georgia", 27, "bold"),
                text_color=dark,
                background_color=background,
                pad=((5, 5), (15, 0))
            )
        ],
        [
            sg.Text(
                "Твій простір для планування справ",
                font=("Arial", 11),
                text_color=dark_pink,
                background_color=background,
                pad=((5, 5), (0, 15))
            )
        ],

        [sg.HorizontalSeparator()],

        [
            sg.Text(
                "НОВЕ ЗАВДАННЯ",
                font=("Arial", 11, "bold"),
                text_color=dark,
                background_color=background,
                pad=((5, 5), (15, 5))
            )
        ],

        [
            sg.Text(
                "Назва завдання",
                text_color=dark,
                background_color=background
            )
        ],
        [
            sg.Input(
                key="todo",
                expand_x=True,
                font=("Arial", 11),
                background_color=white,
                text_color=dark,
                border_width=1
            )
        ],

        [
            sg.Text(
                "Дедлайн",
                text_color=dark,
                background_color=background
            )
        ],
        [
            sg.Input(
                key="deadline",
                expand_x=True,
                font=("Arial", 11),
                background_color=white,
                text_color=dark
            )
        ],
        [
            sg.Text(
                "Формат: РРРР-ММ-ДД або ДД.ММ.РРРР",
                font=("Arial", 9),
                text_color=dark_pink,
                background_color=background
            )
        ],

        [
            sg.Button(
                "＋ Додати",
                key="add",
                button_color=(white, primary),
                font=("Arial", 10, "bold"),
                size=(15, 1)
            ),
            sg.Button(
                "Зберегти зміни",
                key="edit",
                visible=False,
                button_color=(white, dark_pink),
                font=("Arial", 10, "bold")
            ),
            sg.Button(
                "＋ Нове завдання",
                key="new",
                visible=False,
                button_color=(dark, light_pink),
                font=("Arial", 10)
            )
        ],

        [sg.HorizontalSeparator()],

        [
            sg.Text(
                "МОЇ ЗАВДАННЯ",
                font=("Arial", 13, "bold"),
                text_color=dark,
                background_color=background,
                pad=((5, 5), (15, 8))
            )
        ],

        [
            sg.TabGroup(
                [[
                    sg.Tab(
                        "Усі завдання",
                        [[sg.Listbox(
                            values=show_tasks("all"),
                            key="all",
                            **list_style
                        )]],
                        background_color=background
                    ),

                    sg.Tab(
                        "Треба зробити",
                        [[sg.Listbox(
                            values=show_tasks("pending"),
                            key="pending",
                            **list_style
                        )]],
                        background_color=background
                    ),

                    sg.Tab(
                        "Протерміновані",
                        [[sg.Listbox(
                            values=show_tasks("overdue"),
                            key="overdue",
                            **list_style
                        )]],
                        background_color=background
                    ),

                    sg.Tab(
                        "Виконані",
                        [[sg.Listbox(
                            values=show_tasks("done"),
                            key="done_list",
                            **list_style
                        )]],
                        background_color=background
                    )
                ]],
                expand_x=True,
                background_color=background,
                tab_background_color=light_pink,
                selected_background_color=primary,
                selected_title_color=white,
                title_color=dark
            )
        ],

        [
            sg.Button(
                "✓ Виконано",
                key="finish",
                button_color=(white, primary),
                font=("Arial", 10, "bold")
            ),
            sg.Button(
                "Видалити",
                key="delete",
                button_color=(white, dark_pink),
                font=("Arial", 10)
            ),
            sg.Button(
                "Очистити всі",
                key="clear",
                button_color=(dark, light_pink),
                font=("Arial", 10)
            )
        ],

        [sg.HorizontalSeparator()],

        [
            sg.Button(
                "📄 PDF-звіт",
                key="print",
                button_color=(white, primary),
                font=("Arial", 10, "bold")
            ),
            sg.Push(),
            sg.Button(
                "Вихід",
                key="exit",
                button_color=(dark, light_pink),
                font=("Arial", 10)
            )
        ]
    ]

    window = sg.Window(
        "TaskHub",
        layout,
        size=(780, 780),
        resizable=True,
        finalize=True,
        background_color=background,
        margins=(20, 15)
    )

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, "exit"):
            break

        if event in ("all", "pending", "overdue", "done_list"):
            indexes = window[event].get_indexes()

            if indexes:
                category = {
                    "all": "all",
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

                for key in ["all", "pending", "overdue", "done_list"]:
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

        elif event == "print":   # Використовуємо print для printer.py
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
