import pymem
import pymem.process
import time
import ctypes
import sys
import os
import tkinter as tk
import win32api
import win32con
import threading
import math

# ==================== АВТОЗАПУСК ОТ АДМИНИСТРАТОРА ====================
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    script_path = os.path.abspath(sys.argv[0])
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script_path}"', None, 1)
    sys.exit()
# ===================================================================

print("[*] Запуск внешнего софта для BlueStacks...")

try:
    # Подключаемся к процессу эмулятора (может быть HD-Player.exe или BstkVMM.exe)
    pm = pymem.Pymem("HD-Player.exe")
    print("[+] Подключено к BlueStacks.")
except Exception as e:
    print(f"[-] Ошибка: {e}")
    sys.exit()

# ==================== НАСТРОЙКИ (ОФФСЕТЫ) ====================
# ВНИМАНИЕ: Эти адреса меняются после каждого обновления игры!
# Тебе нужно найти их через Cheat Engine и вставить сюда.
# Я ставлю 0, потому что не знаю твою версию игры.

BASE_MODULE = 0x0             # <<< ВСТАВЬ БАЗОВЫЙ АДРЕС МОДУЛЯ (например, 0x12345678)
PLAYER_OFFSET = 0x0           # <<< ВСТАВЬ ОФФСЕТ ДО ЛОКАЛЬНОГО ИГРОКА
ENTITY_LIST_OFFSET = 0x0      # <<< ВСТАВЬ ОФФСЕТ ДО СПИСКА ИГРОКОВ
HEALTH_OFFSET = 0x0           # <<< ВСТАВЬ ОФФСЕТ ДО ЗДОРОВЬЯ
TEAM_OFFSET = 0x0             # <<< ВСТАВЬ ОФФСЕТ ДО КОМАНДЫ
POS_X_OFFSET = 0x0            # <<< ВСТАВЬ ОФФСЕТ ДО КООРДИНАТЫ X
POS_Y_OFFSET = 0x0            # <<< ВСТАВЬ ОФФСЕТ ДО КООРДИНАТЫ Y
POS_Z_OFFSET = 0x0            # <<< ВСТАВЬ ОФФСЕТ ДО КООРДИНАТЫ Z
VIEW_MATRIX_OFFSET = 0x0      # <<< ВСТАВЬ ОФФСЕТ ДО МАТРИЦЫ ВИДА

AIM_KEY = 0x02 # ПКМ
AIM_SMOOTHNESS = 5.0 
AIM_FOV = 200 
# =====================================================

# ==================== ОТРИСОВКА (Tkinter) ====================
root = tk.Tk()
root.attributes("-fullscreen", True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", "black")
root.configure(bg="black")
root.overrideredirect(True)

canvas = tk.Canvas(root, bg="black", highlightthickness=0)
canvas.pack(fill="both", expand=True)

root.bind("<Escape>", lambda e: sys.exit())

def world_to_screen(view_matrix, pos):
    try:
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        
        clip_x = pos[0] * view_matrix[0] + pos[1] * view_matrix[1] + pos[2] * view_matrix[2] + view_matrix[3]
        clip_y = pos[0] * view_matrix[4] + pos[1] * view_matrix[5] + pos[2] * view_matrix[6] + view_matrix[7]
        clip_w = pos[0] * view_matrix[12] + pos[1] * view_matrix[13] + pos[2] * view_matrix[14] + view_matrix[15]
        
        if clip_w < 0.01: return None
            
        ndc_x = clip_x / clip_w
        ndc_y = clip_y / clip_w
        
        screen_x = (screen_w / 2 * ndc_x) + (screen_w / 2)
        screen_y = -(screen_h / 2 * ndc_y) + (screen_h / 2)
        return (screen_x, screen_y)
    except:
        return None

def update():
    try:
        canvas.delete("all")
        
        # Если оффсеты не вставлены, рисуем заглушку
        if BASE_MODULE == 0 or PLAYER_OFFSET == 0:
            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()
            canvas.create_text(screen_w/2, screen_h/2, text="ОФФСЕТЫ НЕ ВСТАВЛЕНЫ!\nИщи адреса в Cheat Engine.", fill="red", font=("Arial", 20))
            root.after(1000, update)
            return

        # Читаем локального игрока
        local_player = pm.read_int(BASE_MODULE + PLAYER_OFFSET)
        if not local_player:
            root.after(100, update)
            return
            
        # Читаем команду игрока
        local_team = pm.read_int(local_player + TEAM_OFFSET)
        
        # Читаем матрицу вида (для BlueStacks это может быть массив float)
        # В 32-битной архитектуре матрица обычно занимает 16 * 4 байта
        view_matrix = []
        for i in range(16):
            view_matrix.append(pm.read_float(local_player + VIEW_MATRIX_OFFSET + (i * 4)))

        # Читаем список сущностей
        entity_list = pm.read_int(BASE_MODULE + ENTITY_LIST_OFFSET)
        
        if not entity_list:
            root.after(100, update)
            return

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        center_x = screen_w / 2
        center_y = screen_h / 2

        best_target = None
        best_dist = AIM_FOV

        # Проходим по списку игроков (обычно до 10-20 в мобильной игре)
        for i in range(1, 20):
            try:
                # Адрес сущности (зависит от структуры, обычно список указателей)
                entity = pm.read_int(entity_list + (i * 4))
                if not entity: continue
                
                health = pm.read_int(entity + HEALTH_OFFSET)
                team = pm.read_int(entity + TEAM_OFFSET)
                
                if team == local_team or health <= 0: continue
                
                pos = [
                    pm.read_float(entity + POS_X_OFFSET),
                    pm.read_float(entity + POS_Y_OFFSET),
                    pm.read_float(entity + POS_Z_OFFSET)
                ]
                
                # Для головы прибавляем смещение (например, +50 по Z)
                head_pos = [pos[0], pos[1], pos[2] + 50]
                
                screen = world_to_screen(view_matrix, head_pos)
                if screen:
                    x, y = screen
                    size = 40
                    canvas.create_rectangle(x - size/2, y - size/2, x + size/2, y + size/2, outline="red", width=2)
                    canvas.create_text(x, y - size/2 - 10, text=f"HP: {health}", fill="red", font=("Arial", 8))
                    
                    dist = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                    if dist < best_dist:
                        best_dist = dist
                        best_target = (x, y)
                    
            except Exception:
                pass

        # Аимбот (двигает мышь)
        if best_target and win32api.GetAsyncKeyState(AIM_KEY):
            target_x, target_y = best_target
            dx = target_x - center_x
            dy = target_y - center_y
            
            move_x = int(dx / AIM_SMOOTHNESS)
            move_y = int(dy / AIM_SMOOTHNESS)
            
            if move_x != 0 or move_y != 0:
                win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, move_x, move_y, 0, 0)

        root.after(10, update)
    except Exception as e:
        print(f"[-] Ошибка в цикле: {e}")
        root.after(100, update)

update()
root.mainloop()