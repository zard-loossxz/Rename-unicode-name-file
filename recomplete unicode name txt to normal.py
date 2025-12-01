import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

def fix_text_content(text):
    """
    Исправляет текст: заменяет символы ﴾ и ﴿ на [ и ],
    а также заменяет римские цифры на арабские в круглых скобках
    """
    # Заменяем специальные скобки на обычные
    text = text.replace('﴾', '[').replace('﴿', ']')
    
    # Заменяем римские цифры внутри скобок на арабские
    def replace_roman(match):
        roman = match.group(1)
        roman_to_arabic = {
            '①': '1', '②': '2', '③': '3', '④': '4', '⑤': '5',
            '⑥': '6', '⑦': '7', '⑧': '8', '⑨': '9', '⑩': '10',
            '⓵': '1', '⓶': '2', '⓷': '3', '⓸': '4', '⓹': '5',
            '⓺': '6', '⓻': '7', '⓼': '8', '⓽': '9', '⓾': '10'
        }
        return f'[{roman_to_arabic.get(roman, roman)}]'
    
    # Ищем римские цифры внутри квадратных скобок
    pattern = r'\[([①②③④⑤⑥⑦⑧⑨⑩⓵⓶⓷⓸⓹⓺⓻⓼⓽⓾])\]'
    text = re.sub(pattern, replace_roman, text)
    
    return text

def fix_filename(filename):
    """
    Исправляет имя файла, заменяя символы ﴾ и ﴿ на [ и ]
    и римские цифры на арабские
    """
    # Получаем имя файла без расширения
    name, ext = os.path.splitext(filename)
    
    # Исправляем имя файла
    fixed_name = fix_text_content(name)
    
    # Возвращаем полное имя с расширением
    return fixed_name + ext

def process_files(folder_path, progress_var, progress_label):
    """
    Обрабатывает все .txt файлы в указанной папке
    """
    if not folder_path:
        return
    
    txt_files = list(Path(folder_path).glob('*.txt'))
    total_files = len(txt_files)
    
    if total_files == 0:
        messagebox.showinfo("Информация", "В выбранной папке не найдено .txt файлов")
        return
    
    processed_count = 0
    renamed_count = 0
    content_fixed_count = 0
    
    for i, file_path in enumerate(txt_files):
        try:
            # Обновляем прогресс
            progress_var.set((i / total_files) * 100)
            progress_label.config(text=f"Обработка: {os.path.basename(file_path)}")
            root.update_idletasks()
            
            # Исправляем содержимое файла
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            fixed_content = fix_text_content(content)
            
            if fixed_content != content:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(fixed_content)
                content_fixed_count += 1
            
            # Исправляем имя файла (если нужно)
            new_filename = fix_filename(file_path.name)
            if new_filename != file_path.name:
                new_path = file_path.parent / new_filename
                file_path.rename(new_path)
                renamed_count += 1
                file_path = new_path  # Обновляем путь для последующих операций
            
            processed_count += 1
            
        except Exception as e:
            print(f"Ошибка при обработке файла {file_path}: {e}")
    
    # Завершаем прогресс
    progress_var.set(100)
    progress_label.config(text="Готово!")
    
    # Показываем результаты
    result_message = (
        f"Обработка завершена!\n\n"
        f"Всего файлов: {total_files}\n"
        f"Успешно обработано: {processed_count}\n"
        f"Переименовано файлов: {renamed_count}\n"
        f"Исправлено содержимое: {content_fixed_count}"
    )
    
    messagebox.showinfo("Результат", result_message)
    
    # Сбрасываем прогресс
    root.after(2000, lambda: progress_var.set(0))
    root.after(2000, lambda: progress_label.config(text="Выберите папку для начала"))

def select_folder():
    """
    Открывает диалог выбора папки
    """
    folder_path = filedialog.askdirectory(title="Выберите папку с .txt файлами")
    if folder_path:
        folder_label.config(text=f"Папка: {folder_path}")
        # Запускаем обработку файлов
        process_files(folder_path, progress_var, progress_label)

# Создаем главное окно
root = tk.Tk()
root.title("Исправление .txt файлов")
root.geometry("600x400")
root.resizable(False, False)

# Устанавливаем стиль
style = ttk.Style()
style.theme_use('clam')

# Заголовок
title_label = tk.Label(
    root,
    text="Исправление названий и содержимого .txt файлов",
    font=("Arial", 14, "bold"),
    pady=20
)
title_label.pack()

# Описание
description_text = (
    "Программа исправляет:\n"
    "1. Символы ﴾ и ﴿ на [ и ]\n"
    "2. Римские цифры в скобках на арабские\n"
    "3. Исправляет имена файлов и содержимое"
)
description_label = tk.Label(
    root,
    text=description_text,
    font=("Arial", 10),
    justify="left",
    pady=10
)
description_label.pack()

# Метка с выбранной папкой
folder_label = tk.Label(
    root,
    text="Папка не выбрана",
    font=("Arial", 9),
    fg="gray",
    wraplength=550
)
folder_label.pack(pady=10)

# Кнопка выбора папки
select_button = ttk.Button(
    root,
    text="Выбрать папку",
    command=select_folder,
    width=20
)
select_button.pack(pady=10)

# Прогресс бар
progress_var = tk.DoubleVar()
progress_bar = ttk.Progressbar(
    root,
    variable=progress_var,
    maximum=100,
    length=400,
    mode='determinate'
)
progress_bar.pack(pady=20)

# Метка прогресса
progress_label = tk.Label(
    root,
    text="Выберите папку для начала",
    font=("Arial", 9)
)
progress_label.pack()

# Пример исправления
example_frame = tk.Frame(root)
example_frame.pack(pady=20)

example_title = tk.Label(
    example_frame,
    text="Пример исправления:",
    font=("Arial", 10, "bold")
)
example_title.grid(row=0, column=0, columnspan=2, pady=5)

before_label = tk.Label(
    example_frame,
    text="До: Том 1 Глава 97 - Промежуточные экзамены ﴾②﴿",
    font=("Arial", 9),
    fg="red"
)
before_label.grid(row=1, column=0, padx=10)

arrow_label = tk.Label(
    example_frame,
    text="→",
    font=("Arial", 12, "bold")
)
arrow_label.grid(row=1, column=1)

after_label = tk.Label(
    example_frame,
    text="После: Том 1 Глава 97 - Промежуточные экзамены [2]",
    font=("Arial", 9),
    fg="green"
)
after_label.grid(row=1, column=2, padx=10)

# Информация внизу
info_label = tk.Label(
    root,
    text="Все файлы будут обработаны автоматически. Рекомендуется сделать резервную копию.",
    font=("Arial", 8),
    fg="gray",
    pady=10
)
info_label.pack(side="bottom")

# Запуск приложения
root.mainloop()