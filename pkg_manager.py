import sys
import os
import json

DB_FILE = 'installed_packages.json'

def load_packages():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_packages(packages):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(packages, f, indent=4, ensure_ascii=False)

def list_packages():
    packages = load_packages()
    if not packages:
        print("Менеджер пакетов: нет установленных модулей.")
        return
    print("Установленные модули системы:")
    for name, version in packages.items():
        print(f" - {name} (версия {version})")

def install_package(name, version="1.0"):
    packages = load_packages()
    packages[name] = version
    save_packages(packages)
    print(f"Модуль '{name}' успешно установлен (версия {version}).")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Использование: python3 pkg_manager.py [list | install <name>]")
        sys.exit(1)
    
    command = sys.argv[1]
    if command == 'list':
        list_packages()
    elif command == 'install' and len(sys.argv) > 2:
        install_package(sys.argv[2])
    else:
        print("Неизвестная команда.")
