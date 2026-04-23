import tkinter as tk
from tkinter import messagebox, simpledialog
import requests
import json
import os

# Константы
API_URL = "https://api.github.com/search/users?q={}"
FAVORITES_FILE = "favorites.json"

# Загрузка избранных пользователей
def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE, "r") as f:
            return json.load(f)
    return []

# Сохранение избранных
def save_favorites(favorites):
    with open(FAVORITES_FILE, "w") as f:
        json.dump(favorites, f, indent=4)

# Основное приложение
class GitHubUserFinder(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GitHub User Finder")
        self.geometry("600x400")
        self.favorites = load_favorites()

        # Создание элементов интерфейса
        self.create_widgets()

    def create_widgets(self):
        # Поле поиска
        self.search_var = tk.StringVar()
        tk.Label(self, text="Введите имя пользователя GitHub:").pack(pady=5)
        tk.Entry(self, textvariable=self.search_var).pack(pady=5)

        # Кнопка поиска
        tk.Button(self, text="Поиск", command=self.search_user).pack(pady=5)

        # Результаты поиска
        self.results_frame = tk.Frame(self)
        self.results_frame.pack(fill=tk.BOTH, expand=True)

        self.results_listbox = tk.Listbox(self.results_frame)
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Прокрутка
        scrollbar = tk.Scrollbar(self.results_frame, orient="vertical")
        scrollbar.config(command=self.results_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_listbox.config(yscrollcommand=scrollbar.set)

        # Кнопки для добавления в избранное
        self.add_fav_button = tk.Button(self, text="Добавить в избранное", command=self.add_to_favorites)
        self.add_fav_button.pack(pady=5)

        # Кнопка просмотра избранных
        tk.Button(self, text="Посмотреть избранное", command=self.show_favorites).pack(pady=5)

    def search_user(self):
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("Внимание", "Поле поиска не должно быть пустым.")
            return
        url = API_URL.format(query)
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_results(data.get("items", []))
        except requests.RequestException as e:
            messagebox.showerror("Ошибка", f"Ошибка при запросе API: {e}")

    def display_results(self, users):
        self.results_listbox.delete(0, tk.END)
        for user in users:
            display_text = f"{user['login']} ({user['html_url']})"
            self.results_listbox.insert(tk.END, display_text)
        # сохраняем текущий список пользователей для добавления в избранное
        self.current_users = users

    def add_to_favorites(self):
        selected_indices = self.results_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("Внимание", "Выберите пользователя для добавления.")
            return
        index = selected_indices[0]
        user = self.current_users[index]
        # Проверка, есть ли уже в избранном
        if any(fav['login'] == user['login'] for fav in self.favorites):
            messagebox.showinfo("Информация", "Пользователь уже в избранном.")
            return
        # Добавляем в избранное
        self.favorites.append(user)
        save_favorites(self.favorites)
        messagebox.showinfo("Готово", f"Пользователь {user['login']} добавлен в избранное.")

    def show_favorites(self):
        fav_window = tk.Toplevel(self)
        fav_window.title("Избранные пользователи")
        fav_listbox = tk.Listbox(fav_window)
        fav_listbox.pack(fill=tk.BOTH, expand=True)
        for fav in self.favorites:
            fav_listbox.insert(tk.END, f"{fav['login']} ({fav['html_url']})")
        # Можно добавить возможность удаления или других функций

if __name__ == "__main__":
    app = GitHubUserFinder()
    app.mainloop()
