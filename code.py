import requests
import os
import time
import sys
import shutil
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Цветовые коды ANSI
R = '\033[31m'; LR = '\033[91m'; G = '\033[32m'; Y = '\033[33m'
LY = '\033[93m'; C = '\033[36m'; B = '\033[1m'; W = '\033[0m'

# Глобальные настройки
settings = {
    "download_css": True,
    "download_js": True,
    "create_subfolders": True
}

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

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

def download_file(url, folder, subfolder_name=""):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        target_folder = os.path.join(folder, subfolder_name) if settings["create_subfolders"] else folder
        if not os.path.exists(target_folder): os.makedirs(target_folder)
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            name = url.split("/")[-1].split("?")[0] or f"file_{os.urandom(2).hex()}"
            filepath = os.path.join(target_folder, name)
            with open(filepath, "wb") as f: f.write(response.content)
            return True
    except: return False

def update_software():
    clear_console()
    animate_text("=== ОБНОВЛЕНИЕ КОДА ===", B + Y)
    upd_url = input(f"\n{C}[?]{W} Вставь прямую ссылку на Raw код: ").strip()
    if not upd_url: return
    try:
        loading_bar(2, "Загрузка")
        res = requests.get(upd_url)
        if res.status_code == 200:
            with open(__file__, "w", encoding="utf-8") as f: f.write(res.text)
            animate_text("\n[+++] ОБНОВЛЕНО! Перезапусти скрипт.", G + B)
            sys.exit()
    except Exception as e: print(f"{R}Ошибка: {e}{W}")
    input("\nEnter...")

def run_test():
    clear_console()
    test_url = "http://example.com"
    animate_text("=== ТЕСТ СИСТЕМЫ ===", B + C)
    try:
        animate_text(f"[*] Шаг 1: Коннект к {test_url}...", Y)
        res = requests.get(test_url, timeout=5)
        if res.status_code == 200: animate_text("[OK] Связь есть", G)
        animate_text("[*] Шаг 2: Тест BeautifulSoup...", Y)
        soup = BeautifulSoup(res.text, 'html.parser')
        animate_text(f"[OK] Сайт: {soup.title.string}", G)
        animate_text("\n[!!!] ВСЁ РАБОТАЕТ", G + B)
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
        elif ch in ["4", ""]: break

def start_installer():
    clear_console()
    animate_text("=== HTML INSTALLER PRO ===", R + B, 0.03)
    url = input(f"\n{C}[?]{W} Введи URL: ").strip()
    if not url.startswith("http"): animate_text("[-] Кривой URL!", R); time.sleep(1); return
    
    project_name = input(f"{C}[?]{W} Имя папки: ").strip() or "dump"
    project_dir = os.path.join("site_dump", project_name)
    
    if os.path.exists(project_dir): shutil.rmtree(project_dir)
    os.makedirs(project_dir)

    try:
        loading_bar(1.5, "Скачивание")
        headers = {'User-Agent': 'Mozilla/5.0'}
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        with open(os.path.join(project_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(res.text)
        animate_text("[+] HTML сохранен", G)

        # ТЕ САМЫЕ ПРОЁБАННЫЕ СТРОЧКИ (Логика ресурсов)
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

        animate_text(f"\n[!] Проект '{project_name}' готов!", G + B)
        input("\nНажми Enter...")
    except Exception as e: animate_text(f"[-] Ошибка: {e}", R); time.sleep(2)

def main():
    while True:
        clear_console()
        print(f"{R}{B}{'='*32}{W}")
        animate_text("      HTML INSTALLER PRO", C + B, 0.05)
        print(f"{R}{B}{'='*32}{W}")
        print(f"  {Y}1.{W} Начать скачивание")
        print(f"  {Y}2.{W} {G}Тест системы{W}")
        print(f"  {Y}3.{W} Настройки")
        print(f"  {Y}4.{W} {LR}Обновить код{W}")
        print(f"  {Y}5.{W} Выйти")
        print(f"{R}{'-' * 32}{W}")
        print(f"  {fire_text('be redSBA team')}")
        
        choice = input(f"\n{C}[>]{W} ").strip()
        if choice == "1": start_installer()
        elif choice == "2": run_test()
        elif choice == "3": manage_settings()
        elif choice == "4": update_software()
        elif choice == "5": break

if __name__ == "__main__":
    main()
