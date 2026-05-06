#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ИНСТРУКЦИЯ ПО УСТАНОВКЕ В TERMUX:
1. Обновите пакеты:
   pkg update && pkg upgrade

2. Установите необходимые системные утилиты:
   pkg install python ffmpeg mpv

3. Установите библиотеку для работы с YouTube/SoundCloud:
   pip install yt-dlp

4. Запустите скрипт:
   python player.py
"""

import subprocess
import yt_dlp
import sys
import os


# Цвета для красивого вывода в консоли Termux
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def clear_screen():
    """Очистка консоли"""
    os.system('clear')


def search_tracks(query, max_results=5):
    """Поиск треков через yt-dlp"""
    print(f"{Colors.OKBLUE}🔎 Поиск '{query}'...{Colors.ENDC}")

    # Настройки для поиска: только аудио, без скачивания, поиск по названию
    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'default_search': 'ytsearch',
        'extract_flat': True,  # Быстрое получение списка без метаданных каждого видео
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Ищем указанное количество результатов
            result = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
            if 'entries' in result:
                return result['entries']
    except Exception as e:
        print(f"{Colors.FAIL}❌ Ошибка поиска: {e}{Colors.ENDC}")
    return []


def play_track(url, title):
    """Воспроизведение через системный mpv"""
    clear_screen()
    print(f"{Colors.OKGREEN}{Colors.BOLD}▶️ Сейчас играет:{Colors.ENDC}")
    print(f"{Colors.BOLD}{title}{Colors.ENDC}")
    print(f"\n{Colors.WARNING}Управление в mpv:{Colors.ENDC}")
    print(" [9] / [0] - Громкость")
    print(" [Space]   - Пауза")
    print(" [q]       - Остановить и вернуться в меню")
    print("-" * 40)

    try:
        # --no-video: только звук
        # --vo=null: отключает вывод видео-окна (важно для Android/Termux)
        subprocess.run(['mpv', '--no-video', '--vo=null', url])
    except FileNotFoundError:
        print(f"{Colors.FAIL}Ошибка: mpv не найден. Установите его через 'pkg install mpv'{Colors.ENDC}")
        sys.exit(1)
    except KeyboardInterrupt:
        pass  # Позволяет прервать песню через Ctrl+C без вылета скрипта


def main():
    while True:
        clear_screen()
        print(f"{Colors.HEADER}{Colors.BOLD}=== TERMUX MUSIC PLAYER (YT/SC) ==={Colors.ENDC}")

        query = input(f"\n{Colors.BOLD}Введите название трека или артиста (или 'q' для выхода): {Colors.ENDC}").strip()

        if not query:
            continue
        if query.lower() == 'q':
            print(f"{Colors.OKBLUE}До свидания!{Colors.ENDC}")
            break

        # Выполняем поиск
        tracks = search_tracks(query)

        if not tracks:
            print(f"{Colors.FAIL}Ничего не найдено.{Colors.ENDC}")
            input("\nНажмите Enter, чтобы попробовать снова...")
            continue

        # Вывод списка найденного
        print(f"\n{Colors.BOLD}Результаты поиска:{Colors.ENDC}")
        for i, track in enumerate(tracks, 1):
            print(f"{Colors.OKGREEN}[{i}]{Colors.ENDC} {track.get('title')}")

        print(f"{Colors.OKGREEN}[0]{Colors.ENDC} Отмена")

        # Выбор номера
        try:
            choice = input(f"\n{Colors.BOLD}Выберите номер трека: {Colors.ENDC}").strip()
            if choice == '0':
                continue

            idx = int(choice) - 1
            if 0 <= idx < len(tracks):
                selected_track = tracks[idx]

                # Получаем прямую ссылку на поток перед игрой
                with yt_dlp.YoutubeDL({'format': 'bestaudio/best', 'quiet': True}) as ydl:
                    info = ydl.extract_info(selected_track['url'], download=False)
                    stream_url = info['url']

                play_track(stream_url, selected_track.get('title'))
            else:
                print(f"{Colors.FAIL}Неверный номер!{Colors.ENDC}")
                input("Нажмите Enter...")
        except (ValueError, IndexError):
            print(f"{Colors.FAIL}Пожалуйста, введите корректное число.{Colors.ENDC}")
            input("Нажмите Enter...")
        except Exception as e:
            print(f"{Colors.FAIL}Произошла ошибка: {e}{Colors.ENDC}")
            input("Нажмите Enter...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.OKBLUE}Принудительный выход.{Colors.ENDC}")
        sys.exit(0)