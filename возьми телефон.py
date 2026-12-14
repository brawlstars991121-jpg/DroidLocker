from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
import os

# Полноэкранный режим (на ПК может игнорироваться, на Android работает)
Window.fullscreen = True
Window.clearcolor = (0, 0, 0, 1)  # Черный фон

class LockerApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        
        # Заголовок
        title = Label(
            text="Ваши файлы зашифрованы!",
            color=get_color_from_hex('#A020F0'),
            font_size='28sp',
            bold=True
        )
        layout.add_widget(title)
        
        # Текст
        text = Label(
            text="Введите код для продолжения:",
            color=get_color_from_hex('#A020F0'),
            font_size='18sp'
        )
        layout.add_widget(text)
        
        # Поле ввода
        self.entry = TextInput(
            password=True,
            multiline=False,
            size_hint=(0.6, 0.1),
            pos_hint={'center_x': 0.5},
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=get_color_from_hex('#A020F0')
        )
        layout.add_widget(self.entry)
        
        # Кнопка
        btn = Button(
            text="ПОДТВЕРДИТЬ",
            size_hint=(0.6, 0.1),
            pos_hint={'center_x': 0.5},
            background_color=get_color_from_hex('#A020F0')
        )
        btn.bind(on_press=self.check_password)
        layout.add_widget(btn)
        
        return layout
    
    def check_password(self, instance):
        if self.entry.text == "попкорм":
            # Пароль верный — выходим
            App.get_running_app().stop()
            os._exit(0)
        else:
            self.entry.text = ""
            self.root.children[0].text = "Неверный код!"

if __name__ == '__main__':
    LockerApp().run()