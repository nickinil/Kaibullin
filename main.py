import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # API configuration
        self.api_key = "YOUR_API_KEY"  # Замените на ваш API ключ
        self.api_url = "https://v6.exchangerate-api.com/v6/{}/latest/{}"
        
        # Загрузка истории
        self.history_file = "conversion_history.json"
        self.history = self.load_history()
        
        # Доступные валюты (популярные)
        self.currencies = {
            "USD": "🇺🇸 Доллар США",
            "EUR": "🇪🇺 Евро",
            "RUB": "🇷🇺 Российский рубль",
            "GBP": "🇬🇧 Британский фунт",
            "JPY": "🇯🇵 Японская иена",
            "CNY": "🇨🇳 Китайский юань",
            "CHF": "🇨🇭 Швейцарский франк",
            "CAD": "🇨🇦 Канадский доллар",
            "AUD": "🇦🇺 Австралийский доллар",
            "INR": "🇮🇳 Индийская рупия",
            "BRL": "🇧🇷 Бразильский реал",
            "KRW": "🇰🇷 Южнокорейская вона",
            "TRY": "🇹🇷 Турецкая лира",
            "UAH": "🇺🇦 Украинская гривна",
            "KZT": "🇰🇿 Казахстанский тенге"
        }
        
        self.create_widgets()
        self.update_rates()
        
    def create_widgets(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="💱 Конвертер валют", 
                                font=('Arial', 20, 'bold'))
        title_label.pack(pady=10)
        
        # Фрейм конвертации
        convert_frame = ttk.LabelFrame(main_frame, text="Конвертация", padding="15")
        convert_frame.pack(fill=tk.X, pady=10)
        
        # Из валюты
        ttk.Label(convert_frame, text="Из валюты:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.from_currency = tk.StringVar(value="USD")
        self.from_combo = ttk.Combobox(convert_frame, textvariable=self.from_currency, 
                                      values=list(self.currencies.keys()), width=15)
        self.from_combo.grid(row=0, column=1, pady=5, padx=10)
        self.from_combo.bind('<<ComboboxSelected>>', lambda e: self.update_rate_display())
        
        # В валюту
        ttk.Label(convert_frame, text="В валюту:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.to_currency = tk.StringVar(value="EUR")
        self.to_combo = ttk.Combobox(convert_frame, textvariable=self.to_currency,
                                    values=list(self.currencies.keys()), width=15)
        self.to_combo.grid(row=1, column=1, pady=5, padx=10)
        self.to_combo.bind('<<ComboboxSelected>>', lambda e: self.update_rate_display())
        
        # Сумма
        ttk.Label(convert_frame, text="Сумма:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.amount_entry = ttk.Entry(convert_frame, width=20)
        self.amount_entry.grid(row=2, column=1, pady=5, padx=10)
        self.amount_entry.bind('<Return>', lambda e: self.convert())
        
        # Кнопка конвертации
        self.convert_btn = ttk.Button(convert_frame, text="🔄 Конвертировать", 
                                     command=self.convert, width=20)
        self.convert_btn.grid(row=2, column=2, pady=5, padx=20)
        
        # Отображение текущего курса
        self.rate_label = ttk.Label(convert_frame, text="", font=('Arial', 10, 'italic'))
        self.rate_label.grid(row=3, column=0, columnspan=3, pady=10)
        
        # Результат
        result_frame = ttk.Frame(convert_frame)
        result_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        self.result_var = tk.StringVar()
        self.result_label = ttk.Label(result_frame, textvariable=self.result_var, 
                                     font=('Arial', 16, 'bold'), foreground='green')
        self.result_label.pack()
        
        # Кнопка обновления курсов
        update_btn = ttk.Button(convert_frame, text="🔄 Обновить курсы валют",
                               command=self.update_rates)
        update_btn.grid(row=5, column=0, columnspan=3, pady=10)
        
        # Фрейм истории
        history_frame = ttk.LabelFrame(main_frame, text="📜 История конвертаций", padding="10")
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Кнопки управления историей
        history_buttons_frame = ttk.Frame(history_frame)
        history_buttons_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(history_buttons_frame, text="🗑 Очистить историю", 
                  command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(history_buttons_frame, text="💾 Экспорт истории", 
                  command=self.export_history).pack(side=tk.LEFT, padx=5)
        
        # Таблица истории
        columns = ("date", "from_currency", "amount", "to_currency", "result", "rate")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=12)
        
        self.history_tree.heading("date", text="Дата")
        self.history_tree.heading("from_currency", text="Из")
        self.history_tree.heading("amount", text="Сумма")
        self.history_tree.heading("to_currency", text="В")
        self.history_tree.heading("result", text="Результат")
        self.history_tree.heading("rate", text="Курс")
        
        self.history_tree.column("date", width=150)
        self.history_tree.column("from_currency", width=80)
        self.history_tree.column("amount", width=120)
        self.history_tree.column("to_currency", width=80)
        self.history_tree.column("result", width=150)
        self.history_tree.column("rate", width=120)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, 
                                 command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Статусная строка
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе. Используйте exchangerate-api.com")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Загрузка истории в таблицу
        self.update_history_display()
        
    def update_rates(self):
        """Обновление курсов валют"""
        self.status_var.set("Обновление курсов валют...")
        
        try:
            # Получение курсов для базовой валюты (USD)
            url = self.api_url.format(self.api_key, "USD")
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data['result'] == 'success':
                    self.rates = data['conversion_rates']
                    self.status_var.set(f"Курсы обновлены. Дата: {data['time_last_update_utc']}")
                    self.update_rate_display()
                    messagebox.showinfo("Успех", "Курсы валют успешно обновлены!")
                else:
                    messagebox.showerror("Ошибка", "Ошибка получения курсов валют")
            else:
                messagebox.showerror("Ошибка", f"Ошибка API: {response.status_code}")
                
        except requests.RequestException as e:
            messagebox.showerror("Ошибка", f"Ошибка соединения: {str(e)}")
            self.status_var.set("Ошибка соединения с API")
            
    def update_rate_display(self):
        """Обновление отображения текущего курса"""
        if hasattr(self, 'rates'):
            from_curr = self.from_currency.get()
            to_curr = self.to_currency.get()
            
            if from_curr in self.rates and to_curr in self.rates:
                rate = self.rates[to_curr] / self.rates[from_curr]
                self.rate_label.config(text=f"Текущий курс: 1 {from_curr} = {rate:.4f} {to_curr}")
                
    def convert(self):
        """Конвертация валюты"""
        # Проверка корректности ввода
        amount_str = self.amount_entry.get().strip()
        
        if not amount_str:
            messagebox.showwarning("Ошибка", "Введите сумму для конвертации!")
            return
            
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                messagebox.showwarning("Ошибка", "Сумма должна быть положительным числом!")
                return
                
            if amount > Decimal('1000000000'):
                messagebox.showwarning("Ошибка", "Сумма слишком большая!")
                return
                
        except:
            messagebox.showwarning("Ошибка", "Введите корректное числовое значение!")
            return
            
        # Проверка наличия курсов
        if not hasattr(self, 'rates'):
            messagebox.showwarning("Ошибка", "Сначала обновите курсы валют!")
            return
            
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        
        try:
            # Расчет конвертации
            rate = Decimal(str(self.rates[to_curr])) / Decimal(str(self.rates[from_curr]))
            result = amount * rate
            result = result.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            
            # Отображение результата
            result_text = f"{amount:.2f} {from_curr} = {result:.2f} {to_curr}"
            self.result_var.set(result_text)
            
            # Сохранение в историю
            history_entry = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "from_currency": from_curr,
                "amount": float(amount),
                "to_currency": to_curr,
                "result": float(result),
                "rate": float(rate)
            }
            
            self.history.append(history_entry)
            self.save_history()
            self.update_history_display()
            
            self.status_var.set(f"Конвертация выполнена: {result_text}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка конвертации: {str(e)}")
            
    def update_history_display(self):
        """Обновление отображения истории"""
        # Очистка таблицы
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
            
        # Добавление записей из истории (последние сверху)
        for entry in reversed(self.history):
            self.history_tree.insert("", 0, values=(
                entry.get('date', ''),
                entry.get('from_currency', ''),
                f"{entry.get('amount', 0):.2f}",
                entry.get('to_currency', ''),
                f"{entry.get('result', 0):.2f}",
                f"{entry.get('rate', 0):.4f}"
            ))
            
    def clear_history(self):
        """Очистка истории"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_display()
            self.status_var.set("История очищена")
            
    def export_history(self):
        """Экспорт истории в JSON файл"""
        if not self.history:
            messagebox.showinfo("Информация", "История пуста")
            return
            
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"currency_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Успех", f"История экспортирована в {filename}")
                self.status_var.set(f"История экспортирована в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать историю: {str(e)}")
                
    def load_history(self):
        """Загрузка истории из JSON файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
        
    def save_history(self):
        """Сохранение истории в JSON файл"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {str(e)}")

def main():
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()

if __name__ == "__main__":
    main()