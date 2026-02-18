#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Text Extractor — Desktop Application
Точка входа в приложение.
"""

import sys
import ctypes
from gui import PDFExtractorGUI


def main():
    """Запуск приложения."""
    # Включение DPI-aware для Windows
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass  # Не критично, если не получится
    
    # Создание и запуск приложения
    app = PDFExtractorGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
