import sqlite3
import hashlib


class AuthDB:
    def __init__(self, db_name="users.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS Users
                            (
                                login
                                TEXT
                                PRIMARY
                                KEY,
                                password
                                TEXT,
                                full_name
                                TEXT
                            )
                            ''')
        self.conn.commit()

    def hash_password(self, password):
        return hashlib.md5(password.encode()).hexdigest()

    def add_user(self, login, password, full_name):
        try:
            hashed_pwd = self.hash_password(password)
            self.cursor.execute("INSERT INTO Users (login, password, full_name) VALUES (?, ?, ?)",
                                (login, hashed_pwd, full_name))
            self.conn.commit()
            print(f"Користувача {login} успішно додано!")
        except sqlite3.IntegrityError:
            print(f"Помилка: користувач з логіном {login} вже існує.")

    def update_password(self, login, new_password):
        self.cursor.execute("SELECT * FROM Users WHERE login = ?", (login,))
        if self.cursor.fetchone():
            hashed_pwd = self.hash_password(new_password)
            self.cursor.execute("UPDATE Users SET password = ? WHERE login = ?", (hashed_pwd, login))
            self.conn.commit()
            print(f"Пароль для {login} успішно оновлено!")
        else:
            print(f"Помилка: користувача {login} не знайдено.")

    def authenticate(self, login, password):
        self.cursor.execute("SELECT password, full_name FROM Users WHERE login = ?", (login,))
        result = self.cursor.fetchone()

        if result:
            stored_hash, full_name = result
            input_hash = self.hash_password(password)
            if input_hash == stored_hash:
                print(f"Вітаємо, {full_name}! Ви успішно увійшли.")
                return True

        print("Помилка: невірний логін або пароль.")
        return False


if __name__ == "__main__":
    db = AuthDB()

    # Створюємо тестового користувача при першому запуску
    db.cursor.execute("SELECT COUNT(*) FROM Users")
    if db.cursor.fetchone()[0] == 0:
        db.add_user("admin", "12345", "Іванов Іван Іванович")

    while True:
        print("\n--- МЕНЮ ---")
        print("1. Додати нового користувача")
        print("2. Оновити пароль")
        print("3. Увійти в систему")
        print("0. Вихід")

        choice = input("Оберіть дію: ")

        if choice == '1':
            login = input("Введіть логін: ")
            pwd = input("Введіть пароль: ")
            name = input("Введіть ПІБ: ")
            db.add_user(login, pwd, name)

        elif choice == '2':
            login = input("Введіть логін: ")
            new_pwd = input("Введіть новий пароль: ")
            db.update_password(login, new_pwd)

        elif choice == '3':
            login = input("Логін: ")
            pwd = input("Пароль: ")
            db.authenticate(login, pwd)

        elif choice == '0':
            print("Вихід...")
            break
        else:
            print("Невірний вибір.")
