
import streamlit as st
from datetime import date, datetime

from web.controller import (
    get_all_todos,
    create_todo,
    finish_todo,
    update_todo,
    update_deadline,
    delete_todo
)

from printer import print_tasks


def parse_deadline(value):
    if not value:
        return None

    for date_format in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue

    return None


def render_app():
    st.title("TaskHub")
    st.write("Твій персональний менеджер завдань.")

    if "revision" not in st.session_state:
        st.session_state["revision"] = 0

    if "pdf_data" not in st.session_state:
        st.session_state["pdf_data"] = None

    todos = get_all_todos()

    completed = []
    overdue = []
    pending = []

    for index, todo in enumerate(todos, start=1):
        if todo["done"]:
            completed.append((index, todo))

        elif todo.get("deadline"):
            task_date = parse_deadline(todo["deadline"])

            if task_date is not None and task_date < date.today():
                overdue.append((index, todo))
            else:
                pending.append((index, todo))

        else:
            pending.append((index, todo))

    st.sidebar.title("TaskHub")
    st.sidebar.caption("МЕНЮ НАВІГАЦІЇ")

    page = st.sidebar.radio(
        "Оберіть розділ",
        [
            "Головна",
            "Усі завдання",
            "Треба зробити",
            "Протерміновані",
            "Виконані",
            "PDF-звіт"
        ],
        label_visibility="collapsed"
    )

    st.sidebar.divider()

    st.sidebar.metric("Усього завдань", len(todos))
    st.sidebar.metric("Виконано", len(completed))

    revision = st.session_state["revision"]

    def show_tasks(task_list, category):
        if not task_list:
            st.info("У цьому списку поки немає завдань.")
            return

        for index, todo in task_list:
            with st.container(border=True):
                st.write(f"**{index}. {todo['text']}**")

                st.write(
                    f"Дедлайн: {todo.get('deadline') or 'Не встановлено'}"
                )

                if todo["done"]:
                    st.success("Виконано")
                elif category == "overdue":
                    st.error("Термін виконання минув")
                else:
                    st.warning("Не виконано")

                col1, col2 = st.columns(2)

                with col1:
                    if not todo["done"]:
                        if st.button(
                            "Виконано",
                            key=f"done_{revision}_{index}"
                        ):
                            try:
                                finish_todo(index)
                            except IndexError:
                                st.error("Такого завдання вже немає")
                            else:
                                st.session_state["revision"] += 1
                                st.session_state["pdf_data"] = None
                                st.rerun()

                with col2:
                    if st.button(
                        "Видалити",
                        key=f"delete_{revision}_{index}"
                    ):
                        try:
                            delete_todo(index)
                        except IndexError:
                            st.error("Такого завдання вже немає")
                        else:
                            st.session_state["revision"] += 1
                            st.session_state["pdf_data"] = None
                            st.rerun()

                with st.expander("Редагувати"):
                    current_deadline = parse_deadline(
                        todo.get("deadline")
                    )

                    with st.form(f"edit_{revision}_{index}"):
                        edited = st.text_input(
                            "Новий текст завдання",
                            value=todo["text"]
                        )

                        edited_deadline = st.date_input(
                            "Новий дедлайн",
                            value=current_deadline
                        )

                        saved = st.form_submit_button("Зберегти зміни")

                    if saved:
                        try:
                            if not edited.strip():
                                raise ValueError(
                                    "Текст завдання не може бути порожнім."
                                )

                            update_todo(index, edited)

                            update_deadline(
                                index,
                                edited_deadline.isoformat()
                                if edited_deadline
                                else ""
                            )

                        except (ValueError, IndexError) as error:
                            st.error(str(error))

                        else:
                            st.success("Завдання змінено!")
                            st.session_state["revision"] += 1
                            st.session_state["pdf_data"] = None
                            st.rerun()

    if page == "Головна":
        st.header("Головна")
        st.write("Вітаємо у TaskHub!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Усього", len(todos))
        col2.metric("Виконано", len(completed))
        col3.metric("Залишилося", len(pending) + len(overdue))

        st.divider()

        st.subheader("Додати нове завдання")

        with st.form("add_form", clear_on_submit=True):
            text = st.text_input("Назва завдання")

            deadline = st.date_input(
                "Оберіть дату дедлайну",
                value=None,
                min_value=date.today()
            )

            submitted = st.form_submit_button(
                "Додати завдання",
                use_container_width=True
            )

        if submitted:
            try:
                if not text.strip():
                    raise ValueError("Введіть текст завдання.")

                if deadline:
                    create_todo(text, deadline.isoformat())
                else:
                    create_todo(text)

            except ValueError as error:
                st.error(str(error))

            else:
                st.success("Завдання додано!")
                st.session_state["revision"] += 1
                st.session_state["pdf_data"] = None
                st.rerun()

        st.divider()

        st.subheader("Останні завдання")
        show_tasks(list(enumerate(todos[-3:], start=max(1, len(todos) - 2)))[::-1], "all")

    elif page == "Усі завдання":
        st.header("Усі завдання")
        st.write(f"Загальна кількість: {len(todos)}")
        show_tasks(
            list(enumerate(todos, start=1)),
            "all"
        )

    elif page == "Треба зробити":
        st.header("Треба зробити")
        st.write(f"Кількість завдань: {len(pending)}")
        show_tasks(pending, "pending")

    elif page == "Протерміновані":
        st.header("Протерміновані")
        st.write(f"Кількість завдань: {len(overdue)}")
        show_tasks(overdue, "overdue")

    elif page == "Виконані":
        st.header("Виконані")
        st.write(f"Кількість завдань: {len(completed)}")
        show_tasks(completed, "completed")

    elif page == "PDF-звіт":
        st.header("PDF-звіт")
        st.write("Створи звіт зі своїми завданнями.")

        col1, col2, col3 = st.columns(3)

        col1.metric("Усього", len(todos))
        col2.metric("Виконано", len(completed))
        col3.metric("Не виконано", len(todos) - len(completed))

        st.divider()

        if not todos:
            st.info("Додай завдання, щоб створити PDF-звіт.")

        else:
            if st.button(
                "Створити PDF-звіт",
                use_container_width=True
            ):
                try:
                    filename = print_tasks(todos)

                    with open(filename, "rb") as file:
                        st.session_state["pdf_data"] = file.read()

                    st.success("PDF-звіт успішно створено!")

                except Exception as error:
                    st.error(f"Помилка створення PDF: {error}")

            if st.session_state["pdf_data"] is not None:
                st.download_button(
                    label="Завантажити PDF-звіт",
                    data=st.session_state["pdf_data"],
                    file_name="звіт_завдань.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
