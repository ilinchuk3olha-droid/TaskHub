import os
import tempfile
from datetime import datetime

import pandas as pd
import qrcode
from fpdf import FPDF


class Printer:
    def __init__(self, filename="звіт_завдань.pdf"):
        self.filename = filename

    def create_pdf(self, tasks):
        font_path = "C:/Windows/Fonts/arial.ttf"
        bold_font_path = "C:/Windows/Fonts/arialbd.ttf"

        if not os.path.exists(font_path):
            raise FileNotFoundError("Не знайдено шрифт Arial.")

        if not os.path.exists(bold_font_path):
            raise FileNotFoundError("Не знайдено жирний шрифт Arial.")

        pdf = FPDF()
        pdf.add_font("Arial", "", font_path)
        pdf.add_font("Arial", "B", bold_font_path)

        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        pdf.set_font("Arial", "B", 18)
        pdf.cell(
            0, 12,
            "TaskHub - Звіт завдань",
            ln=True,
            align="C"
        )

        pdf.set_font("Arial", "", 11)
        pdf.cell(
            0, 10,
            f"Дата створення: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
            ln=True
        )

        completed = sum(
            1 for task in tasks if task.get("done", False)
        )
        pending = len(tasks) - completed

        pdf.cell(0, 8, f"Усього завдань: {len(tasks)}", ln=True)
        pdf.cell(0, 8, f"Виконано: {completed}", ln=True)
        pdf.cell(0, 8, f"Не виконано: {pending}", ln=True)

        qr_text = (
            f"TaskHub\n"
            f"Усього завдань: {len(tasks)}\n"
            f"Виконано: {completed}\n"
            f"Не виконано: {pending}"
        )

        qr = qrcode.make(qr_text)

        with tempfile.NamedTemporaryFile(
            suffix=".png",
            delete=False
        ) as temp:
            qr_path = temp.name

        try:
            qr.save(qr_path)
            pdf.image(qr_path, x=155, y=35, w=35, h=35)

            data = []

            for number, task in enumerate(tasks, start=1):
                status = (
                    "Виконано"
                    if task.get("done", False)
                    else "Не виконано"
                )

                data.append({
                    "№": number,
                    "Завдання": task.get("text", ""),
                    "Статус": status,
                    "Дедлайн": task.get("deadline", "") or "Не встановлено"
                })

            df = pd.DataFrame(
                data,
                columns=["№", "Завдання", "Статус", "Дедлайн"]
            )

            pdf.ln(35)

            widths = [12, 85, 43, 45]
            headers = list(df.columns)

            pdf.set_font("Arial", "B", 10)

            for header, width in zip(headers, widths):
                pdf.cell(
                    width, 10,
                    str(header),
                    border=1,
                    align="C"
                )

            pdf.ln()

            pdf.set_font("Arial", "", 9)

            for _, row in df.iterrows():
                values = [str(value) for value in row]

                heights = []

                for value, width in zip(values, widths):
                    lines = pdf.multi_cell(
                        width,
                        5,
                        value,
                        split_only=True
                    )
                    heights.append(len(lines) * 5)

                row_height = max(heights)

                if pdf.get_y() + row_height > pdf.page_break_trigger:
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 10)

                    for header, width in zip(headers, widths):
                        pdf.cell(
                            width, 10,
                            str(header),
                            border=1,
                            align="C"
                        )

                    pdf.ln()
                    pdf.set_font("Arial", "", 9)

                x = pdf.get_x()
                y = pdf.get_y()

                for value, width in zip(values, widths):
                    pdf.multi_cell(
                        width,
                        5,
                        value,
                        border=1
                    )
                    x += width
                    pdf.set_xy(x, y)

                pdf.set_y(y + row_height)

            pdf.output(self.filename)

        finally:
            if os.path.exists(qr_path):
                os.remove(qr_path)

        return self.filename


def print_tasks(tasks, filename="звіт_завдань.pdf"):
    printer = Printer(filename)
    return printer.create_pdf(tasks)
