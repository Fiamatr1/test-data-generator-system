import os
import subprocess
from threading import Thread
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
import ttkbootstrap as tb
from ttkbootstrap.constants import *

from generator import GenerationConfig, generate_input
from runner import execute_solution


class TestSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Система тестирования решений")
        self.user_solution_path = tb.StringVar()
        self.ref_solution_path = tb.StringVar()
        self.selected_language = tb.StringVar(value="Python")

        self.times = []
        self.memories = []
        self.create_widgets()

    def create_widgets(self):
        top = tb.Frame(self.root)
        top.pack(fill=X, padx=10, pady=5)

        tb.Label(top, text="Файл решения:").pack(side=LEFT)
        tb.Entry(top, textvariable=self.user_solution_path, width=40).pack(side=LEFT, padx=5)
        tb.Button(top, text="Обзор...", bootstyle=PRIMARY, command=self.browse_user_solution).pack(side=LEFT, padx=5)

        tb.Label(top, text="Эталон (необязательно):").pack(side=LEFT, padx=(10, 5))
        tb.Entry(top, textvariable=self.ref_solution_path, width=40).pack(side=LEFT, padx=5)
        tb.Button(top, text="Обзор...", bootstyle=INFO, command=self.browse_ref_solution).pack(side=LEFT, padx=5)

        tb.Label(top, text="Язык:").pack(side=LEFT, padx=(10, 5))
        lang_combo = tb.Combobox(
            top,
            textvariable=self.selected_language,
            values=["Python", "Java"],
            width=10,
            state="readonly",
        )
        lang_combo.pack(side=LEFT)

        gen_frame = tb.Labelframe(self.root, text="Параметры генерации", bootstyle=PRIMARY)
        gen_frame.pack(fill=X, padx=10, pady=5)

        self.array_enabled = tb.BooleanVar(value=True)
        self.string_enabled = tb.BooleanVar(value=True)

        check_frame = tb.Frame(gen_frame)
        check_frame.pack(fill=X, pady=2)
        tb.Checkbutton(check_frame, text="Массив", variable=self.array_enabled).pack(side=LEFT, padx=10)
        tb.Checkbutton(check_frame, text="Строка", variable=self.string_enabled).pack(side=LEFT, padx=10)

        self.arr_len = tb.IntVar(value=5)
        self.arr_min = tb.IntVar(value=1)
        self.arr_max = tb.IntVar(value=100)

        array_frame = tb.Frame(gen_frame)
        array_frame.pack(fill=X, pady=2)
        tb.Label(array_frame, text="Массив — Длина:").grid(row=0, column=0)
        tb.Entry(array_frame, textvariable=self.arr_len, width=5).grid(row=0, column=1)
        tb.Label(array_frame, text="Мин:").grid(row=0, column=2)
        tb.Entry(array_frame, textvariable=self.arr_min, width=5).grid(row=0, column=3)
        tb.Label(array_frame, text="Макс:").grid(row=0, column=4)
        tb.Entry(array_frame, textvariable=self.arr_max, width=5).grid(row=0, column=5)

        self.str_min = tb.IntVar(value=5)
        self.str_max = tb.IntVar(value=10)

        string_frame = tb.Frame(gen_frame)
        string_frame.pack(fill=X, pady=2)
        tb.Label(string_frame, text="Строка — Мин длина:").grid(row=0, column=0)
        tb.Entry(string_frame, textvariable=self.str_min, width=5).grid(row=0, column=1)
        tb.Label(string_frame, text="Макс длина:").grid(row=0, column=2)
        tb.Entry(string_frame, textvariable=self.str_max, width=5).grid(row=0, column=3)

        self.output_text = tb.Text(self.root, height=20)
        self.output_text.pack(fill=BOTH, expand=True, padx=10, pady=5)

        bottom = tb.Frame(self.root)
        bottom.pack(fill=X, padx=10, pady=10)

        self.run_btn = tb.Button(
            bottom,
            text="▶ Запустить тестирование",
            bootstyle=SUCCESS,
            command=self.run_testing_thread,
        )
        self.run_btn.pack(side=RIGHT)

    def browse_user_solution(self):
        filetypes = [("Python/Java files", "*.py *.java")]
        path = filedialog.askopenfilename(title="Выберите файл решения", filetypes=filetypes)
        if path:
            self.user_solution_path.set(path)

    def browse_ref_solution(self):
        filetypes = [("Python/Java files", "*.py *.java")]
        path = filedialog.askopenfilename(title="Выберите эталонный файл", filetypes=filetypes)
        if path:
            self.ref_solution_path.set(path)

    def get_generation_config(self) -> GenerationConfig:
        return GenerationConfig(
            array_enabled=self.array_enabled.get(),
            arr_len=self.arr_len.get(),
            arr_min=self.arr_min.get(),
            arr_max=self.arr_max.get(),
            string_enabled=self.string_enabled.get(),
            str_min=self.str_min.get(),
            str_max=self.str_max.get(),
        )

    def run_testing_thread(self):
        self.run_btn.config(state="disabled")
        Thread(target=self.run_testing, daemon=True).start()

    def run_testing(self):
        self.output_text.delete(1.0, "end")
        self.times.clear()
        self.memories.clear()
        txt_results = []

        solution_path = self.user_solution_path.get()
        if not os.path.isfile(solution_path):
            messagebox.showerror("Ошибка", "Файл решения не выбран или не существует.")
            self.run_btn.config(state="normal")
            return

        lang = self.selected_language.get()
        ref_path = self.ref_solution_path.get()
        use_ref = os.path.isfile(ref_path)
        config = self.get_generation_config()

        self.output_text.insert("end", f"Язык: {lang}\nЗапуск...\n\n")

        for i in range(1, 6):
            self.output_text.insert("end", f"=== Тест {i} ===\n")
            try:
                input_data = generate_input(config)
                self.output_text.insert("end", f"Входные данные:\n{input_data}\n")

                user_res, ref_res = execute_solution(
                    lang=lang,
                    solution_path=solution_path,
                    input_data=input_data,
                    ref_path=ref_path if use_ref else None,
                    timeout=5,
                )

                self.times.append(user_res.duration)
                self.memories.append(user_res.mem_usage_mb)

                self.output_text.insert("end", "Вывод пользователя:\n" + user_res.stdout + "\n")
                if user_res.stderr:
                    self.output_text.insert("end", "Ошибки:\n" + user_res.stderr + "\n")

                stdout_ref = ""
                stderr_ref = ""
                if use_ref and ref_res:
                    stdout_ref = ref_res.stdout
                    stderr_ref = ref_res.stderr
                    self.output_text.insert("end", "Вывод эталона:\n" + stdout_ref + "\n")
                    if stderr_ref:
                        self.output_text.insert("end", "Ошибки эталона:\n" + stderr_ref + "\n")

                match = "Да"
                if use_ref and ref_res:
                    match = "Да" if user_res.stdout.strip() == stdout_ref.strip() else "Нет"

                entry = (
                    f"=== Тест {i} ===\n"
                    f"Входные данные:\n{input_data}\n\n"
                    f"Вывод пользователя:\n{user_res.stdout.strip()}\n"
                )
                if user_res.stderr.strip():
                    entry += f"Ошибки пользователя:\n{user_res.stderr.strip()}\n"
                if use_ref and ref_res:
                    entry += f"Вывод эталона:\n{stdout_ref.strip()}\n"
                    if stderr_ref.strip():
                        entry += f"Ошибки эталона:\n{stderr_ref.strip()}\n"
                entry += (
                    f"Время выполнения: {user_res.duration:.4f} сек\n"
                    f"Память: {user_res.mem_usage_mb:.2f} МБ\n"
                    f"Совпадает с эталоном: {match}\n\n"
                )
                txt_results.append(entry)

            except subprocess.TimeoutExpired:
                self.output_text.insert("end", "Ошибка: Превышено время выполнения!\n")
            except subprocess.CalledProcessError as ce:
                self.output_text.insert("end", f"Ошибка компиляции: {ce}\n")
            except Exception as e:
                self.output_text.insert("end", f"Ошибка: {str(e)}\n")

        self.output_text.insert("end", "\nТестирование завершено.\n")
        self.run_btn.config(state="normal")
        self.save_results_to_txt(txt_results)
        self.output_text.insert("end", "\nРезультаты сохранены в файл: result.txt\n")
        self.plot_stats()

    def save_results_to_txt(self, results):
        with open("result.txt", mode="w", encoding="utf-8") as file:
            for entry in results:
                file.write(entry + "\n")

    def plot_stats(self):
        if not self.times or not self.memories:
            return
        tests = list(range(1, len(self.times) + 1))

        plt.figure(figsize=(10, 4))

        plt.subplot(1, 2, 1)
        plt.plot(tests, self.times, marker="o", color="blue")
        plt.title("Время выполнения (сек)")
        plt.xlabel("Номер теста")
        plt.ylabel("Время")

        plt.subplot(1, 2, 2)
        plt.plot(tests, self.memories, marker="o", color="green")
        plt.title("Использование памяти (MB)")
        plt.xlabel("Номер теста")
        plt.ylabel("Память")

        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    app = tb.Window(themename="superhero")
    app.geometry("1400x750")
    gui = TestSystemGUI(app)
    app.mainloop()