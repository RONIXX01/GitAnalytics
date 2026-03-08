import os
import subprocess
import chardet
from datetime import datetime
from fpdf import FPDF
from gigachat import GigaChat

def load_git():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    path_file = os.path.join(BASE_DIR, "repo_path.txt")

    with open(path_file, "r", encoding="utf-8") as f:
        return f.read().strip()

GIT_DIR = load_git()

# запуск гит команд
def run_git(args):
    try:
        raw = subprocess.run(
            ["git", "-C", GIT_DIR] + args,
            capture_output=True
        ).stdout

        enc = chardet.detect(raw)["encoding"] or "utf-8"
        return raw.decode(enc, errors="ignore").strip()

    except Exception as e:
        return f"Ошибка Git: {e}"

def get_last_commit():
    return run_git(["log", "-1", "--pretty=%B"])

def get_commits_count():
    result = run_git(["log", "--since=1 week ago", "--pretty=oneline"])
    if "Ошибка" in result:
        return 0
    if not result.strip():
        return 0
    return len(result.splitlines())

# расчет KPI (очень простенький)
def calculate_kpi(week_commits):

    if week_commits >= 10:
        return {"score": "Высокий", "percentage": 100, "commits": week_commits}
    elif week_commits >= 5:
        return {"score": "Средний", "percentage": 65, "commits": week_commits}
    elif week_commits >= 1:
        return {"score": "Низкий", "percentage": 30, "commits": week_commits}
    else:
        return {"score": "Критический", "percentage": 0, "commits": week_commits}

# подруб гигачата
def generate_gigachat_text(last_commit, week_count):
    client = GigaChat(
        credentials="MDE5YTliZTgtMzYwMy03MTk1LThhNDYtYmFhZDBjOGY4M2ZjOjcwN2MzMzZlLTQ1YmQtNDJhMi04ODg2LTk1MTQxNDRiNjAwMQ==",
        scope="GIGACHAT_API_PERS",
        verify_ssl_certs=False,
        verbose=False
    )

    prompt = f"""
Сгенерируй аналитический отчёт о состоянии проекта.

Последний коммит:
{last_commit}

Количество коммитов за 7 дней: {week_count}

Сделай выводы о прогрессе, рисках и активности команды. Пиши кратко, по делу.
"""

    response = client.chat(prompt)
    return response.choices[0].message.content

# создание pdf-файла
def save_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Отчёт по проекту", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 10,
             f"Generated: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
             new_x="LMARGIN", new_y="NEXT")

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FONT_PATH = os.path.join(BASE_DIR, "DejaVuSans.ttf")

    pdf.add_font("DejaVu", "", FONT_PATH)
    pdf.set_font("DejaVu", "", 12)

    pdf.multi_cell(0, 8, text)

    filename = os.path.join(BASE_DIR, "report.pdf")
    pdf.output(filename)

    return filename

def main():
    last_commit = get_last_commit()
    week_count = get_commits_count()
    kpi = calculate_kpi(week_count)
    ai_text = generate_gigachat_text(last_commit, week_count)

    report = f"""
ОТЧЁТ ПO ПРОЕКТУ
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}

ПРОСТОЙ KPI:
├─ Коммитов за неделю: {kpi['commits']}
├─ Уровень KPI: {kpi['score']}
└─ Производительность: {kpi['percentage']}%

Последний коммит:
{last_commit}

АНАЛИТИКА ИИ:
{ai_text}
"""

    return save_pdf(report)


if __name__ == "__main__":
    main()