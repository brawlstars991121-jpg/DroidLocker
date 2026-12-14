# ============================================================
# FAKE CMD WINDOW (Автозапуск + Авто-закрытие)
# ============================================================

import os
import sys
import time
import subprocess
import winreg

def add_to_startup():
    """Прописывает программу в автозагрузку"""
    try:
        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
        else:
            exe_path = sys.executable.replace("python.exe", "pythonw.exe")
            exe_path = f'"{exe_path}" "{os.path.abspath(sys.argv[0])}"'
        
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "SystemDecrypt", 0, winreg.REG_SZ, exe_path)
        winreg.CloseKey(key)
    except: pass

def remove_from_startup():
    """Удаляет программу из автозагрузки"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, "SystemDecrypt")
        winreg.CloseKey(key)
    except: pass

def main():
    # 1. Добавляем в автозагрузку (чтобы запускалось после перезагрузки)
    add_to_startup()

    # 2. Создаем bat-файл для CMD
    bat_path = os.path.join(os.environ['TEMP'], "fake_dir.bat")
    
    with open(bat_path, "w", encoding="cp866") as f:
        f.write("@echo off\n")
        f.write("color 05\n") # Фиолетовый текст на черном
        f.write("mode con: cols=100 lines=25\n")
        f.write("title SYSTEM DECRYPTION\n")
        f.write("echo [*] Scanning system files...\n")
        f.write("dir C:\\Windows\\System32 /s /b\n")
        f.write("echo.\n")
        f.write("echo [!] DECRYPTING COMPLETE\n")
        f.write("timeout /t 2 /nobreak >nul\n")
        f.write("exit\n")

    # 3. Запускаем CMD в отдельном окне
    subprocess.Popen(f'cmd.exe /c "{bat_path}"', creationflags=subprocess.CREATE_NEW_CONSOLE)

    # 4. Ждем 2.5 секунды и убиваем CMD (чтобы точно закрылось)
    time.sleep(2.5) 
    os.system("taskkill /F /IM cmd.exe >nul 2>&1")
    
    # 5. Удаляем bat-файл
    try:
        os.remove(bat_path)
    except: pass

    # 6. Удаляем себя из автозагрузки (чтобы не зациклилось)
    remove_from_startup()

    sys.exit()

if __name__ == "__main__":
    main()