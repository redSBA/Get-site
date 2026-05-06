import requests
import os
import sys
import time
import shutil
import hashlib
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# --- КОНФИГУРАЦИЯ ---
VERSION = "Beta 1.2"
SOURCE_URL = "https://raw.githubusercontent.com/redSBA/Get-site/main/code.py"
FILE_NAME = __file__

# ANSI Цвета
R = '\033[31m'; LR = '\033[91m'; G = '\033[32m'; Y = '\033[33m'
LY = '\033[93m'; C = '\033[36m'; B = '\033[1m'; W = '\033[0m'

settings = {
    "download_css": True,
    "download_js": True,
    "create_subfolders": True
}

# --- СИСТЕМНЫЕ ФУНКЦИИ ---
def clear_console():
    os.system('clear' if os.name != 'nt' else 'cls')

def get_clean_hash(content):
    """Очищает текст от мусора и разных переносов строк для точного сравнения"""
    clean_content = content.replace('\r\n', '\n').strip()
    return hashlib.md5(clean_content.encode('utf-8')).hexdigest()

def fire_text(text):
    colors = [R, LR, Y, LY]
    result = ""
    for i, char in enumerate(text):
        color = colors[min(i // (max(1, len(text) // len(colors))), len(colors) - 1)]
        result += f"{B}{color}{char}"
    return result + W

def animate_text(text, color=W, speed=0.01):
    sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char); sys.stdout.flush(); time.sleep(speed)
    sys.stdout.write(W + "\n")

def loading_bar(duration=1, label="Обработка"):
    chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    for i in range(int(duration * 10)):
        sys.stdout.write(f"\r{C}[{chars[i % len(chars)]}]{W} {label}...")
        sys.stdout.flush(); time.sleep(0.1)
    sys.stdout.write(f"\r{G}[+] Готово!          {W}\n")

# --- ЛОГИКА ОБНОВЛЕНИЯ ---
def force_update():
    clear_console()
    animate_text("=== ПРИНУДИТЕЛЬНОЕ ОБНОВЛЕНИЕ ===", B + Y)
    try:
        loading_bar(1.5, "Загрузка кода")
        response = requests.get(SOURCE_URL, timeout=10)
        if response.status_code == 200:
            with open(FILE_NAME, "w", encoding="utf-8") as f:
                f.write(response.text)
            animate_text("\n[+++] КОД УСПЕШНО ПЕРЕЗАПИСАН!", G + B)
            animate_text("[!] Скрипт закроется. Запусти его снова.", Y)
            sys.exit()
    except Exception as e:
        animate_text(f"[-] Ошибка: {e}", R)
    input(f"\n{C}Нажми Enter...{W}")

def check_for_updates(silent=False):
    try:
        response = requests.get(SOURCE_URL, timeout=5)
        if response.status_code == 200:
            new_code = response.text
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                current_code = f.read()
            if get_clean_hash(new_code) != get_clean_hash(current_code):
                return True
    except: pass
    return False

# --- ФУНКЦИИ ПРИЛОЖЕНИЯ ---
def download_file(url, folder, subfolder_name=""):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        target_folder = os.path.join(folder, subfolder_name) if settings["create_subfolders"] else folder
        if not os.path.exists(target_folder): os.makedirs(target_folder)
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            name = url.split("/")[-1].split("?")[0] or f"file_{os.urandom(2).hex()}"
            with open(os.path.join(target_folder, name), "wb") as f: f.write(response.content)
            return True
    except: return False

def start_installer():
    clear_console()
    animate_text(f"=== HTML INSTALLER {VERSION} ===", R + B, 0.03)
    print(f"{Y}[ Введи 0 для отмены и выхода в меню ]{W}")
    
    url = input(f"\n{C}[?]{W} Введи URL сайта: ").strip()
    
    if url == "0":
        return # Выход из функции обратно в main()

    if not url.startswith("http"):
        animate_text("[-] Ошибка: Нужен http/https", R); time.sleep(1.5); return
    
    project_name = input(f"{C}[?]{W} Имя папки (или 0 для отмены): ").strip() or "dump"
    if project_name == "0": return

    project_dir = os.path.join("site_dump", project_name)
    if os.path.exists(project_dir): shutil.rmtree(project_dir)
    os.makedirs(project_dir)

    try:
        loading_bar(1.5, "Скачивание")
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        with open(os.path.join(project_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(res.text)
        
        animate_text("[+] index.html сохранен", G)

        if settings["download_css"]:
            for css in soup.find_all("link", rel="stylesheet"):
                css_url = urljoin(url, css.get("href"))
                if download_file(css_url, project_dir, "css"):
                    print(f"  {Y}[CSS]{W} {css_url.split('/')[-1]}")

        if settings["download_js"]:
            for js in soup.find_all("script", src=True):
                js_url = urljoin(url, js.get("src"))
                if download_file(js_url, project_dir, "js"):
                    print(f"  {Y}[JS]{W} {js_url.split('/')[-1]}")

        animate_text(f"\n[!] Проект готов в папке '{project_name}'!", G + B)
        input(f"\n{C}Нажми Enter...{W}")
    except Exception as e:
        animate_text(f"[-] Ошибка: {e}", R); time.sleep(3)

def run_test():
    clear_console()
    animate_text(f"=== ТЕСТ СИСТЕМЫ {VERSION} ===", B + C)
    try:
        loading_bar(1, "Проверка")
        res = requests.get("http://example.com", timeout=5)
        if res.status_code == 200: animate_text("[OK] Интернет активен", G)
        animate_text("\n[!!!] ВСЕ СИСТЕМЫ В НОРМЕ", B + G)
    except Exception as e: animate_text(f"[-] Ошибка: {e}", R)
    input("\nEnter...")

def manage_settings():
    while True:
        clear_console()
        animate_text("--- НАСТРОЙКИ ---", C)
        print(f"  {Y}1.{W} CSS: {'[ВКЛ]' if settings['download_css'] else '[ВЫКЛ]'}")
        print(f"  {Y}2.{W} JS:  {'[ВКЛ]' if settings['download_js'] else '[ВЫКЛ]'}")
        print(f"  {Y}3.{W} Папки: {'[ДА]' if settings['create_subfolders'] else '[НЕТ]'}")
        print(f"  {Y}4.{W} Назад")
        ch = input(f"\n{C}[>]{W} ").strip()
        if ch == "1": settings["download_css"] = not settings["download_css"]
        elif ch == "2": settings["download_js"] = not settings["download_js"]
        elif ch == "3": settings["create_subfolders"] = not settings["create_subfolders"]
        elif ch == "4" or ch == "": break

def main():
    clear_console()
    print(f"{fire_text('redSBA team Loader')}")
    
    if check_for_updates(silent=True):
        print(f"{LR}[!] Доступно обновление на GitHub!{W}")
        confirm = input(f"{C}[?]{W} Обновить код? (y/n): ").lower()
        if confirm == 'y': force_update()

    while True:
        clear_console()
        print(f"{R}{B}{'='*32}{W}")
        animate_text(f"      HTML INSTALLER {VERSION}", C + B, 0.05)
        print(f"{R}{B}{'='*32}{W}")
        print(f"  {Y}1.{W} Начать скачивание")
        print(f"  {Y}2.{W} Тест системы")
        print(f"  {Y}3.{W} Настройки")
        print(f"  {Y}4.{W} {LR}Обновить скрипт{W}")
        print(f"  {Y}5.{W} Выйти")
        print(f"{R}{'-' * 32}{W}")
        print(f"  {fire_text('be redSBA team')}")
        
        choice = input(f"\n{C}[>]{W} ").strip()
        if choice == "1": start_installer()
        elif choice == "2": run_test()
        elif choice == "3": manage_settings()
        elif choice == "4": force_update()
        elif choice == "5": 
            clear_console(); animate_text("Удачи!", R); break

if __name__ == "__main__":
    main()
