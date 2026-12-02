
import streamlit as st
from datetime import date
from web.controller import (
    get_all_todos,
    create_todo,
    finish_todo,
    update_todo,
    update_deadline,
    delete_todo
)


def render_app():
    st.title("TaskHub")
    st.write("Вебзастосунок для керування завданнями.")

    if "revision" not in st.session_state:
        st.session_state["revision"] = 0

    with st.form("add_form", clear_on_submit=True):
        text = st.text_input("Нове завдання")

        deadline = st.date_input(
            "Оберіть дату дедлайну",
            value=None,
            min_value=date.today()
        )

        submitted = st.form_submit_button("Додати завдання")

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
            st.rerun()

    todos = get_all_todos()

    completed = []
    overdue = []
    pending = []

    for index, todo in enumerate(todos, start=1):
        if todo["done"]:
            completed.append((index, todo))

        elif todo.get("deadline"):
            try:
                task_date = date.fromisoformat(todo["deadline"])

                if task_date < date.today():
                    overdue.append((index, todo))
                else:
                    pending.append((index, todo))

            except ValueError:
                pending.append((index, todo))

        else:
            pending.append((index, todo))

    st.subheader("Мої списки завдань")

    tab1, tab2, tab3 = st.tabs([
        "Треба зробити",
        "Протерміновані",
        "Виконані"
    ])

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
                            st.rerun()

                with st.expander("Редагувати"):
                    current_deadline = (
                        date.fromisoformat(todo["deadline"])
                        if todo.get("deadline")
                        else None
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
                            st.rerun()

    with tab1:
        st.subheader(f"Треба зробити: {len(pending)}")
        show_tasks(pending, "pending")

    with tab2:
        st.subheader(f"Протерміновані: {len(overdue)}")
        show_tasks(overdue, "overdue")

    with tab3:
        st.subheader(f"Виконані: {len(completed)}")
        show_tasks(completed, "completed")