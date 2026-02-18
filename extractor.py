#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль извлечения текста из PDF-файлов.
Содержит основную логику обработки PDF с использованием PyMuPDF (fitz).
"""

import os
import re
from typing import List, Tuple, Optional, Callable
from dataclasses import dataclass
import fitz  # PyMuPDF


@dataclass
class ProcessingResult:
    """Результат обработки одного PDF-файла."""
    pdf_path: str
    txt_path: str
    success: bool
    error_message: Optional[str] = None
    original_size: int = 0
    result_size: int = 0
    pages_count: int = 0


@dataclass
class ProcessingConfig:
    """Конфигурация обработки."""
    compact_mode: bool = True  # 1 страница = 1 строка
    output_folder: str = ""
    max_files: int = 10
    max_total_size_mb: int = 1024  # 1 ГБ


class PDFExtractor:
    """
    Класс для извлечения текста из PDF-файлов.
    Поддерживает прогресс-обработку и отмену операции.
    """
    
    def __init__(self, config: ProcessingConfig):
        self.config = config
        self.cancelled = False
        self.progress_callback: Optional[Callable[[int, int, str], None]] = None
        self.log_callback: Optional[Callable[[str], None]] = None
    
    def set_progress_callback(self, callback: Callable[[int, int, str], None]):
        """Установить callback для обновления прогресс-бара."""
        self.progress_callback = callback
    
    def set_log_callback(self, callback: Callable[[str], None]):
        """Установить callback для логирования."""
        self.log_callback = callback
    
    def cancel(self):
        """Отменить текущую операцию."""
        self.cancelled = True
    
    def reset(self):
        """Сбросить состояние для новой операции."""
        self.cancelled = False
    
    def _log(self, message: str):
        """Отправить сообщение в лог."""
        if self.log_callback:
            self.log_callback(message)
    
    def _update_progress(self, current: int, total: int, status: str = ""):
        """Обновить прогресс-бар."""
        if self.progress_callback:
            self.progress_callback(current, total, status)
    
    def validate_files(self, pdf_paths: List[str]) -> Tuple[bool, str]:
        """
        Проверить файлы на соответствие лимитам.
        
        Returns:
            (успех, сообщение об ошибке или "OK")
        """
        if not pdf_paths:
            return False, "Не выбрано ни одного файла"
        
        if len(pdf_paths) > self.config.max_files:
            return False, f"Превышен лимит файлов: {len(pdf_paths)} из {self.config.max_files}"
        
        total_size = sum(os.path.getsize(p) for p in pdf_paths if os.path.exists(p))
        total_size_mb = total_size / (1024 * 1024)
        
        if total_size_mb > self.config.max_total_size_mb:
            return False, f"Превышен лимит размера: {total_size_mb:.1f} МБ из {self.config.max_total_size_mb} МБ"
        
        # Проверка доступности файлов
        for path in pdf_paths:
            if not os.path.exists(path):
                return False, f"Файл не найден: {path}"
            if not path.lower().endswith('.pdf'):
                return False, f"Не PDF-файл: {path}"
        
        return True, "OK"
    
    def extract_text_from_page(self, page: fitz.Page) -> str:
        """
        Извлечь текст из одной страницы.
        
        Args:
            page: Страница PyMuPDF
            
        Returns:
            Обработанный текст страницы
        """
        page_text = page.get_text()
        
        if self.config.compact_mode:
            # Компактный режим: 1 страница = 1 строка
            line = page_text.replace('\n', ' ').replace('\r', ' ')
            line = re.sub(r'\s+', ' ', line).strip()
            return line
        else:
            # Обычный режим: сохраняем структуру
            return page_text.strip()
    
    def process_single_pdf(self, pdf_path: str, output_folder: str) -> ProcessingResult:
        """
        Обработать один PDF-файл.
        
        Args:
            pdf_path: Путь к PDF-файлу
            output_folder: Папка для сохранения .txt
            
        Returns:
            Результат обработки
        """
        pdf_filename = os.path.basename(pdf_path)
        txt_filename = os.path.splitext(pdf_filename)[0] + '.txt'
        txt_path = os.path.join(output_folder, txt_filename)
        
        try:
            document = fitz.open(pdf_path)
            lines = []
            pages_count = len(document)
            
            for page_num in range(pages_count):
                if self.cancelled:
                    document.close()
                    return ProcessingResult(
                        pdf_path=pdf_path,
                        txt_path=txt_path,
                        success=False,
                        error_message="Отменено пользователем"
                    )
                
                page = document[page_num]
                page_text = self.extract_text_from_page(page)
                
                if page_text:  # Добавляем только непустые строки
                    lines.append(page_text)
            
            document.close()
            
            # Объединяем страницы
            if self.config.compact_mode:
                compact_text = '\n'.join(lines)
            else:
                compact_text = '\n\n'.join(lines)
            
            # Сохраняем результат
            with open(txt_path, 'w', encoding='utf-8') as txt_file:
                txt_file.write(compact_text)
            
            original_size = os.path.getsize(pdf_path)
            result_size = len(compact_text.encode('utf-8'))
            
            return ProcessingResult(
                pdf_path=pdf_path,
                txt_path=txt_path,
                success=True,
                original_size=original_size,
                result_size=result_size,
                pages_count=pages_count
            )
            
        except fitz.FileDataError as e:
            return ProcessingResult(
                pdf_path=pdf_path,
                txt_path=txt_path,
                success=False,
                error_message=f"Ошибка файла: {str(e)}"
            )
        except Exception as e:
            return ProcessingResult(
                pdf_path=pdf_path,
                txt_path=txt_path,
                success=False,
                error_message=str(e)
            )
    
    def process_files(self, pdf_paths: List[str], output_folder: str) -> List[ProcessingResult]:
        """
        Обработать список PDF-файлов.
        
        Args:
            pdf_paths: Список путей к PDF-файлам
            output_folder: Папка для сохранения .txt файлов
            
        Returns:
            Список результатов обработки
        """
        self.reset()
        results = []
        
        # Валидация
        valid, message = self.validate_files(pdf_paths)
        if not valid:
            self._log(f"✗ Ошибка валидации: {message}")
            return results
        
        self._log(f"Начало обработки {len(pdf_paths)} файлов...")
        total_files = len(pdf_paths)
        
        for idx, pdf_path in enumerate(pdf_paths):
            if self.cancelled:
                self._log("⛔ Обработка отменена пользователем")
                break
            
            pdf_filename = os.path.basename(pdf_path)
            self._update_progress(idx, total_files, f"Обработка: {pdf_filename}")
            self._log(f"→ Обработка: {pdf_filename}")
            
            result = self.process_single_pdf(pdf_path, output_folder)
            results.append(result)
            
            if result.success:
                size_kb = result.result_size / 1024
                compression = 100 - (result.result_size / max(result.original_size, 1) * 100)
                self._log(f"✓ {pdf_filename} → {os.path.basename(result.txt_path)} ({size_kb:.1f} КБ, сжатие {compression:.1f}%)")
            else:
                self._log(f"✗ {pdf_filename} → Ошибка: {result.error_message}")
        
        if not self.cancelled:
            self._update_progress(total_files, total_files, "Готово")
            self._log(f"✓ Обработка завершена. Успешно: {sum(1 for r in results if r.success)}/{len(results)}")
        else:
            self._log(f"⛔ Обработка прервана. Обработано: {len(results)}/{total_files}")
        
        return results
