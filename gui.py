#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль графического интерфейса пользователя.
Использует customtkinter для современного внешнего вида.
"""

import os
import sys
import threading
from tkinter import filedialog, messagebox
from typing import List, Optional
import customtkinter as ctk

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extractor import PDFExtractor, ProcessingConfig


class PDFExtractorGUI(ctk.CTk):
    """Основное окно приложения."""
    
    def __init__(self):
        super().__init__()
        
        # Настройка окна
        self.title("PDF Text Extractor")
        self.geometry("600x600")
        self.minsize(500, 500)
        
        # Настройка темы
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Данные
        self.selected_files: List[str] = []
        self.output_folder: str = os.getcwd()
        self.extractor: Optional[PDFExtractor] = None
        self.processing = False
        
        # Построение интерфейса
        self._create_widgets()
    
    def _create_widgets(self):
        """Создать все элементы интерфейса."""
        
        # === Заголовок ===
        self.title_label = ctk.CTkLabel(
            self, text="PDF Text Extractor",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=10)
        
        # === Кнопки выбора ===
        self.btn_frame = ctk.CTkFrame(self)
        self.btn_frame.pack(fill="x", padx=20, pady=10)
        
        self.select_pdf_btn = ctk.CTkButton(
            self.btn_frame, text="📁 Выбрать PDF файлы",
            command=self._select_pdf_files,
            height=35, font=ctk.CTkFont(size=14)
        )
        self.select_pdf_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        self.select_folder_btn = ctk.CTkButton(
            self.btn_frame, text="📂 Папка для .txt",
            command=self._select_output_folder,
            height=35, font=ctk.CTkFont(size=14)
        )
        self.select_folder_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        # === Статистика ===
        self.stats_frame = ctk.CTkFrame(self)
        self.stats_frame.pack(fill="x", padx=20, pady=5)
        
        self.files_count_label = ctk.CTkLabel(
            self.stats_frame, text="Файлов: 0 / 10",
            font=ctk.CTkFont(size=13)
        )
        self.files_count_label.pack(side="left", padx=10)
        
        self.total_size_label = ctk.CTkLabel(
            self.stats_frame, text="Размер: 0 МБ",
            font=ctk.CTkFont(size=13)
        )
        self.total_size_label.pack(side="left", padx=10)
        
        # === Список файлов ===
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        self.list_label = ctk.CTkLabel(
            self.list_frame, text="Выбранные файлы:",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.list_label.pack(anchor="w", padx=5, pady=2)
        
        # Прокручиваемый контейнер
        self.scroll_frame = ctk.CTkScrollableFrame(self.list_frame)
        self.scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # === Настройки ===
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.pack(fill="x", padx=20, pady=5)
        
        self.compact_mode_var = ctk.BooleanVar(value=True)
        self.compact_checkbox = ctk.CTkCheckBox(
            self.settings_frame, 
            text="Компактный режим (1 страница = 1 строка)",
            variable=self.compact_mode_var,
            font=ctk.CTkFont(size=13)
        )
        self.compact_checkbox.pack(anchor="w", padx=10, pady=5)
        
        self.folder_label = ctk.CTkLabel(
            self.settings_frame, 
            text=f"Сохранение: {self.output_folder}",
            text_color="gray",
            font=ctk.CTkFont(size=11)
        )
        self.folder_label.pack(anchor="w", padx=10, pady=2)
        
        # === Прогресс-бар ===
        self.progress_frame = ctk.CTkFrame(self)
        self.progress_frame.pack(fill="x", padx=20, pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame, mode="determinate",
            height=20
        )
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(
            self.progress_frame, text="Готов к работе",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(pady=2)
        
        # === Кнопки управления (ВЫШЕ логов) ===
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.pack(fill="x", padx=20, pady=15)
        
        self.start_btn = ctk.CTkButton(
            self.bottom_frame, text="▶ НАЧАТЬ ОБРАБОТКУ",
            command=self._start_processing,
            height=50,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color="#28a745", hover_color="#34c759"
        )
        self.start_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        self.cancel_btn = ctk.CTkButton(
            self.bottom_frame, text="⛔ Отмена",
            command=self._cancel_processing,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#dc3545", hover_color="#ff4444",
            state="disabled"
        )
        self.cancel_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        # === Лог ===
        self.log_frame = ctk.CTkFrame(self)
        self.log_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        self.log_label = ctk.CTkLabel(
            self.log_frame, text="Лог операций:",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.log_label.pack(anchor="w", padx=5, pady=2)
        
        self.log_textbox = ctk.CTkTextbox(
            self.log_frame, font=ctk.CTkFont(family="Consolas", size=11)
        )
        self.log_textbox.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_textbox.configure(state="disabled")
    
    def _select_pdf_files(self):
        """Открыть диалог выбора PDF-файлов."""
        filetypes = [("PDF файлы", "*.pdf")]
        paths = filedialog.askopenfilenames(
            title="Выберите PDF файлы",
            filetypes=filetypes
        )
        
        if not paths:
            return
        
        # Проверка лимита
        if len(self.selected_files) + len(paths) > 10:
            messagebox.showerror(
                "Ошибка",
                f"Максимум 10 файлов. Можно добавить ещё {10 - len(self.selected_files)}"
            )
            return
        
        # Добавление файлов
        for path in paths:
            if path not in self.selected_files:
                self.selected_files.append(path)
                self._add_file_to_list(path)
        
        self._update_stats()
    
    def _add_file_to_list(self, pdf_path: str):
        """Добавить файл в визуальный список."""
        frame = ctk.CTkFrame(self.scroll_frame)
        frame.pack(fill="x", pady=1)
        
        label = ctk.CTkLabel(
            frame, text=os.path.basename(pdf_path),
            anchor="w", font=ctk.CTkFont(size=12)
        )
        label.pack(side="left", fill="x", expand=True, padx=5)
        
        def remove_file():
            self.selected_files.remove(pdf_path)
            frame.destroy()
            self._update_stats()
        
        btn = ctk.CTkButton(
            frame, text="✕", width=30, height=24,
            command=remove_file,
            fg_color="#cc3333", hover_color="#ff4444"
        )
        btn.pack(side="right", padx=5)
    
    def _update_stats(self):
        """Обновить статистику по файлам."""
        count = len(self.selected_files)
        total_size = sum(
            os.path.getsize(f) for f in self.selected_files
            if os.path.exists(f)
        )
        total_size_mb = total_size / (1024 * 1024)
        
        self.files_count_label.configure(text=f"Файлов: {count} / 10")
        self.total_size_label.configure(text=f"Размер: {total_size_mb:.1f} МБ")
    
    def _select_output_folder(self):
        """Выбрать папку для сохранения .txt файлов."""
        folder = filedialog.askdirectory(
            title="Выберите папку для сохранения",
            initialdir=self.output_folder
        )
        
        if folder:
            self.output_folder = folder
            self.folder_label.configure(text=f"Сохранение: {self.output_folder}")
    
    def _start_processing(self):
        """Начать обработку файлов."""
        if self.processing:
            return
        
        if not self.selected_files:
            messagebox.showwarning("Внимание", "Выберите хотя бы один PDF файл")
            return
        
        # Проверка лимитов
        total_size = sum(
            os.path.getsize(p) for p in self.selected_files 
            if os.path.exists(p)
        )
        total_size_mb = total_size / (1024 * 1024)
        
        if total_size_mb > 1024:
            messagebox.showerror("Ошибка", f"Превышен лимит размера: {total_size_mb:.1f} МБ")
            return
        
        # Подготовка
        self.processing = True
        self._clear_log()
        self.start_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.select_pdf_btn.configure(state="disabled")
        self.select_folder_btn.configure(state="disabled")
        
        # Конфигурация
        config = ProcessingConfig(
            compact_mode=self.compact_mode_var.get(),
            output_folder=self.output_folder
        )
        
        self.extractor = PDFExtractor(config)
        self.extractor.set_progress_callback(self._on_progress)
        self.extractor.set_log_callback(self._on_log)
        
        # Запуск в отдельном потоке
        thread = threading.Thread(
            target=self._process_files,
            args=(self.selected_files.copy(), self.output_folder),
            daemon=True
        )
        thread.start()
    
    def _process_files(self, paths: list, output_folder: str):
        """Обработка файлов в отдельном потоке."""
        try:
            self.extractor.process_files(paths, output_folder)
        except Exception as e:
            self._on_log(f"✗ Критическая ошибка: {str(e)}")
        finally:
            # Возвращаем UI в исходное состояние
            self.after(0, self._processing_complete)
    
    def _cancel_processing(self):
        """Отменить обработку."""
        if self.extractor:
            self.extractor.cancel()
        self._on_log("⛔ Отмена обработки...")
    
    def _processing_complete(self):
        """Завершение обработки."""
        self.processing = False
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.select_pdf_btn.configure(state="normal")
        self.select_folder_btn.configure(state="normal")
    
    def _on_progress(self, current: int, total: int, status: str = ""):
        """Callback для обновления прогресс-бара."""
        progress = (current / max(total, 1)) * 100
        self.progress_bar.set(progress / 100)
        if status:
            self.progress_label.configure(text=status)
        else:
            self.progress_label.configure(text=f"Прогресс: {current}/{total}")
    
    def _on_log(self, message: str):
        """Callback для логирования."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")
    
    def _clear_log(self):
        """Очистить лог."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", "end")
        self.log_textbox.configure(state="disabled")
