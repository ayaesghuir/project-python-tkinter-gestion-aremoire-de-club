import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
import pandas as pd
from PIL import Image, ImageTk
import io
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ClubInventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestion Armoire de Club")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2c3e50')
        
        self.current_user = None
        self.init_database()
        self.show_login()
    
    def init_database(self):
        """Initialise la base de données SQLite"""
        self.conn = sqlite3.connect('club_inventory.db')
        self.cursor = self.conn.cursor()
        
        # Table des utilisateurs
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        # Table des objets
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                description TEXT,
                quantity INTEGER DEFAULT 1,
                available INTEGER DEFAULT 1,
                photo BLOB,
                date_added TEXT
            )
        ''')
        
        # Table des emprunts
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER,
                borrower_name TEXT NOT NULL,
                loan_date TEXT,
                return_date TEXT,
                status TEXT DEFAULT 'En cours',
                FOREIGN KEY (item_id) REFERENCES items (id)
            )
        ''')
        
        # Ajouter un utilisateur par défaut
        try:
            self.cursor.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin')")
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass
    
    def show_login(self):
        """Affiche la page de connexion"""
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='#34495e', padx=50, pady=50)
        frame.place(relx=0.5, rely=0.5, anchor='center')
        
        tk.Label(frame, text="🔐 Connexion", font=('Arial', 24, 'bold'), 
                bg='#34495e', fg='white').pack(pady=20)
        
        tk.Label(frame, text="Nom d'utilisateur:", font=('Arial', 12), 
                bg='#34495e', fg='white').pack(pady=5)
        username_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        username_entry.pack(pady=5)
        
        tk.Label(frame, text="Mot de passe:", font=('Arial', 12), 
                bg='#34495e', fg='white').pack(pady=5)
        password_entry = tk.Entry(frame, font=('Arial', 12), width=25, show='*')
        password_entry.pack(pady=5)
        
        def login():
            username = username_entry.get()
            password = password_entry.get()
            
            self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", 
                              (username, password))
            user = self.cursor.fetchone()
            
            if user:
                self.current_user = username
                self.show_home()
            else:
                messagebox.showerror("Erreur", "Identifiants incorrects")
        
        tk.Button(frame, text="Se connecter", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', command=login, 
                 padx=20, pady=10).pack(pady=20)
        
        password_entry.bind('<Return>', lambda e: login())
    
    def show_home(self):
        """Affiche la page d'accueil"""
        self.clear_window()
        
        # Barre de titre
        title_frame = tk.Frame(self.root, bg='#1abc9c', height=80)
        title_frame.pack(fill='x')
        
        tk.Label(title_frame, text=f"🗂️ Gestion d'Armoire - Bienvenue {self.current_user}", 
                font=('Arial', 20, 'bold'), bg='#1abc9c', fg='white').pack(pady=20)
        
        # Menu de navigation
        menu_frame = tk.Frame(self.root, bg='#34495e')
        menu_frame.pack(fill='x', pady=10)
        
        buttons = [
            ("📦 Gérer les Objets", self.show_items_management),
            ("📤 Gérer les Emprunts", self.show_loans_management),
            ("📊 Statistiques", self.show_statistics),
            ("🚪 Déconnexion", self.show_login)
        ]
        
        for text, command in buttons:
            tk.Button(menu_frame, text=text, font=('Arial', 12, 'bold'),
                     bg='#3498db', fg='white', command=command,
                     padx=20, pady=10).pack(side='left', padx=10)
        
        # Résumé rapide
        summary_frame = tk.Frame(self.root, bg='#2c3e50')
        summary_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        self.cursor.execute("SELECT COUNT(*) FROM items")
        total_items = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT SUM(available) FROM items")
        available_items = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT COUNT(*) FROM loans WHERE status='En cours'")
        active_loans = self.cursor.fetchone()[0]
        
        stats = [
            ("📦 Total d'objets", total_items, '#3498db'),
            ("✅ Disponibles", available_items, '#2ecc71'),
            ("📤 Emprunts actifs", active_loans, '#e74c3c')
        ]
        
        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(summary_frame, bg=color, padx=30, pady=30)
            card.grid(row=0, column=i, padx=20, pady=20, sticky='nsew')
            
            tk.Label(card, text=label, font=('Arial', 14), 
                    bg=color, fg='white').pack()
            tk.Label(card, text=str(value), font=('Arial', 36, 'bold'), 
                    bg=color, fg='white').pack()
        
        summary_frame.grid_columnconfigure(0, weight=1)
        summary_frame.grid_columnconfigure(1, weight=1)
        summary_frame.grid_columnconfigure(2, weight=1)
    
    def show_items_management(self):
        """Affiche la gestion des objets"""
        self.clear_window()
        
        tk.Button(self.root, text="🏠 Retour", command=self.show_home,
                 bg='#95a5a6', fg='white', font=('Arial', 10)).pack(anchor='nw', padx=10, pady=10)
        
        tk.Label(self.root, text="📦 Gestion des Objets", font=('Arial', 20, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=10)
        
        # Boutons d'action
        btn_frame = tk.Frame(self.root, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Ajouter", command=self.add_item,
                 bg='#2ecc71', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="✏️ Modifier", command=self.edit_item,
                 bg='#f39c12', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="🗑️ Supprimer", command=self.delete_item,
                 bg='#e74c3c', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="📤 Exporter Excel", command=self.export_items_excel,
                 bg='#16a085', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        # Tableau des objets
        tree_frame = tk.Frame(self.root, bg='#2c3e50')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.items_tree = ttk.Treeview(tree_frame, 
                                       columns=('ID', 'Nom', 'Catégorie', 'Quantité', 'Disponible', 'Date'),
                                       show='headings', yscrollcommand=scrollbar.set)
        
        for col in ('ID', 'Nom', 'Catégorie', 'Quantité', 'Disponible', 'Date'):
            self.items_tree.heading(col, text=col)
            self.items_tree.column(col, width=120)
        
        self.items_tree.pack(fill='both', expand=True)
        scrollbar.config(command=self.items_tree.yview)
        
        self.refresh_items_list()
    
    def refresh_items_list(self):
        """Rafraîchit la liste des objets"""
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        
        self.cursor.execute("SELECT id, name, category, quantity, available, date_added FROM items")
        for row in self.cursor.fetchall():
            self.items_tree.insert('', 'end', values=row)
    
    def add_item(self):
        """Ajoute un nouvel objet"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un objet")
        dialog.geometry("500x600")
        dialog.configure(bg='#34495e')
        
        photo_data = None
        
        tk.Label(dialog, text="Nom:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        name_entry = tk.Entry(dialog, width=40, font=('Arial', 11))
        name_entry.pack(pady=5)
        
        tk.Label(dialog, text="Catégorie:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        category_entry = ttk.Combobox(dialog, width=38, font=('Arial', 11),
                                     values=['Informatique', 'Électronique', 'Documents', 'Autre'])
        category_entry.pack(pady=5)
        
        tk.Label(dialog, text="Description:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        desc_text = tk.Text(dialog, width=40, height=5, font=('Arial', 10))
        desc_text.pack(pady=5)
        
        tk.Label(dialog, text="Quantité:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        qty_entry = tk.Spinbox(dialog, from_=1, to=100, width=38, font=('Arial', 11))
        qty_entry.pack(pady=5)
        
        photo_canvas = tk.Canvas(dialog, width=200, height=150, bg='white')
        photo_canvas.pack(pady=10)
        
        def load_photo():
            nonlocal photo_data
            file_path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
            if file_path:
                img = Image.open(file_path)
                img.thumbnail((200, 150))
                
                # Convertir en bytes pour la DB
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                photo_data = img_byte_arr.getvalue()
                
                # Afficher sur canvas
                photo_canvas.delete('all')
                photo_tk = ImageTk.PhotoImage(img)
                photo_canvas.image = photo_tk
                photo_canvas.create_image(100, 75, image=photo_tk)
        
        tk.Button(dialog, text="📷 Ajouter une photo", command=load_photo,
                 bg='#3498db', fg='white', font=('Arial', 10)).pack(pady=5)
        
        def save():
            name = name_entry.get()
            category = category_entry.get()
            description = desc_text.get('1.0', 'end-1c')
            quantity = int(qty_entry.get())
            
            if not name:
                messagebox.showerror("Erreur", "Le nom est obligatoire")
                return
            
            self.cursor.execute('''
                INSERT INTO items (name, category, description, quantity, available, photo, date_added)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, category, description, quantity, quantity, photo_data, 
                  datetime.now().strftime('%Y-%m-%d')))
            self.conn.commit()
            
            messagebox.showinfo("Succès", "Objet ajouté avec succès")
            dialog.destroy()
            self.refresh_items_list()
        
        tk.Button(dialog, text="💾 Enregistrer", command=save,
                 bg='#2ecc71', fg='white', font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(pady=15)
    
    def edit_item(self):
        """Modifie un objet sélectionné"""
        selection = self.items_tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un objet à modifier")
            return
        
        item_id = self.items_tree.item(selection[0])['values'][0]
        self.cursor.execute("SELECT * FROM items WHERE id=?", (item_id,))
        item = self.cursor.fetchone()
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Modifier l'objet")
        dialog.geometry("500x500")
        dialog.configure(bg='#34495e')
        
        tk.Label(dialog, text="Nom:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        name_entry = tk.Entry(dialog, width=40, font=('Arial', 11))
        name_entry.insert(0, item[1])
        name_entry.pack(pady=5)
        
        tk.Label(dialog, text="Catégorie:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        category_entry = ttk.Combobox(dialog, width=38, font=('Arial', 11),
                                     values=['Informatique', 'Électronique', 'Documents', 'Autre'])
        category_entry.set(item[2])
        category_entry.pack(pady=5)
        
        tk.Label(dialog, text="Description:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        desc_text = tk.Text(dialog, width=40, height=5, font=('Arial', 10))
        desc_text.insert('1.0', item[3] or '')
        desc_text.pack(pady=5)
        
        tk.Label(dialog, text="Quantité:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        qty_entry = tk.Spinbox(dialog, from_=1, to=100, width=38, font=('Arial', 11))
        qty_entry.delete(0, 'end')
        qty_entry.insert(0, item[4])
        qty_entry.pack(pady=5)
        
        def save():
            self.cursor.execute('''
                UPDATE items SET name=?, category=?, description=?, quantity=?
                WHERE id=?
            ''', (name_entry.get(), category_entry.get(), desc_text.get('1.0', 'end-1c'),
                  int(qty_entry.get()), item_id))
            self.conn.commit()
            
            messagebox.showinfo("Succès", "Objet modifié avec succès")
            dialog.destroy()
            self.refresh_items_list()
        
        tk.Button(dialog, text="💾 Enregistrer", command=save,
                 bg='#f39c12', fg='white', font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(pady=15)
    
    def delete_item(self):
        """Supprime un objet"""
        selection = self.items_tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un objet à supprimer")
            return
        
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer cet objet ?"):
            item_id = self.items_tree.item(selection[0])['values'][0]
            self.cursor.execute("DELETE FROM items WHERE id=?", (item_id,))
            self.conn.commit()
            messagebox.showinfo("Succès", "Objet supprimé")
            self.refresh_items_list()
    
    def export_items_excel(self):
        """Exporte les objets vers Excel"""
        self.cursor.execute("SELECT id, name, category, description, quantity, available, date_added FROM items")
        df = pd.DataFrame(self.cursor.fetchall(), 
                         columns=['ID', 'Nom', 'Catégorie', 'Description', 'Quantité', 'Disponible', 'Date'])
        
        file_path = filedialog.asksaveasfilename(defaultextension='.xlsx',
                                                filetypes=[("Excel files", "*.xlsx")])
        if file_path:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("Succès", f"Données exportées vers {file_path}")
    
    def show_loans_management(self):
        """Affiche la gestion des emprunts"""
        self.clear_window()
        
        tk.Button(self.root, text="🏠 Retour", command=self.show_home,
                 bg='#95a5a6', fg='white', font=('Arial', 10)).pack(anchor='nw', padx=10, pady=10)
        
        tk.Label(self.root, text="📤 Gestion des Emprunts", font=('Arial', 20, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=10)
        
        btn_frame = tk.Frame(self.root, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Nouvel Emprunt", command=self.add_loan,
                 bg='#3498db', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="✅ Retour d'Objet", command=self.return_loan,
                 bg='#2ecc71', fg='white', font=('Arial', 11, 'bold'),
                 padx=15, pady=8).pack(side='left', padx=5)
        
        tree_frame = tk.Frame(self.root, bg='#2c3e50')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.loans_tree = ttk.Treeview(tree_frame,
                                       columns=('ID', 'Objet', 'Emprunteur', 'Date Emprunt', 'Date Retour', 'Statut'),
                                       show='headings', yscrollcommand=scrollbar.set)
        
        for col in ('ID', 'Objet', 'Emprunteur', 'Date Emprunt', 'Date Retour', 'Statut'):
            self.loans_tree.heading(col, text=col)
            self.loans_tree.column(col, width=120)
        
        self.loans_tree.pack(fill='both', expand=True)
        scrollbar.config(command=self.loans_tree.yview)
        
        self.refresh_loans_list()
    
    def refresh_loans_list(self):
        """Rafraîchit la liste des emprunts"""
        for item in self.loans_tree.get_children():
            self.loans_tree.delete(item)
        
        self.cursor.execute('''
            SELECT l.id, i.name, l.borrower_name, l.loan_date, l.return_date, l.status
            FROM loans l
            JOIN items i ON l.item_id = i.id
            ORDER BY l.loan_date DESC
        ''')
        
        for row in self.cursor.fetchall():
            self.loans_tree.insert('', 'end', values=row)
    
    def add_loan(self):
        """Ajoute un nouvel emprunt"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Nouvel Emprunt")
        dialog.geometry("400x350")
        dialog.configure(bg='#34495e')
        
        tk.Label(dialog, text="Objet:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        
        self.cursor.execute("SELECT id, name FROM items WHERE available > 0")
        available_items = self.cursor.fetchall()
        
        if not available_items:
            messagebox.showwarning("Attention", "Aucun objet disponible")
            dialog.destroy()
            return
        
        item_var = tk.StringVar()
        item_combo = ttk.Combobox(dialog, textvariable=item_var, width=38, font=('Arial', 11))
        item_combo['values'] = [f"{item[0]} - {item[1]}" for item in available_items]
        item_combo.pack(pady=5)
        
        tk.Label(dialog, text="Nom de l'emprunteur:", bg='#34495e', fg='white', font=('Arial', 11)).pack(pady=5)
        borrower_entry = tk.Entry(dialog, width=40, font=('Arial', 11))
        borrower_entry.pack(pady=5)
        
        def save():
            if not item_var.get() or not borrower_entry.get():
                messagebox.showerror("Erreur", "Tous les champs sont requis")
                return
            
            item_id = int(item_var.get().split(' - ')[0])
            borrower = borrower_entry.get()
            
            self.cursor.execute('''
                INSERT INTO loans (item_id, borrower_name, loan_date, status)
                VALUES (?, ?, ?, 'En cours')
            ''', (item_id, borrower, datetime.now().strftime('%Y-%m-%d')))
            
            self.cursor.execute("UPDATE items SET available = available - 1 WHERE id=?", (item_id,))
            self.conn.commit()
            
            messagebox.showinfo("Succès", "Emprunt enregistré")
            dialog.destroy()
            self.refresh_loans_list()
        
        tk.Button(dialog, text="💾 Enregistrer", command=save,
                 bg='#3498db', fg='white', font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(pady=20)
    
    def return_loan(self):
        """Enregistre le retour d'un objet"""
        selection = self.loans_tree.selection()
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un emprunt")
            return
        
        loan_id = self.loans_tree.item(selection[0])['values'][0]
        
        self.cursor.execute("SELECT item_id, status FROM loans WHERE id=?", (loan_id,))
        loan = self.cursor.fetchone()
        
        if loan[1] == 'Retourné':
            messagebox.showinfo("Info", "Cet objet a déjà été retourné")
            return
        
        self.cursor.execute('''
            UPDATE loans SET status='Retourné', return_date=?
            WHERE id=?
        ''', (datetime.now().strftime('%Y-%m-%d'), loan_id))
        
        self.cursor.execute("UPDATE items SET available = available + 1 WHERE id=?", (loan[0],))
        self.conn.commit()
        
        messagebox.showinfo("Succès", "Retour enregistré")
        self.refresh_loans_list()
    
    def show_statistics(self):
        """Affiche les statistiques"""
        self.clear_window()
        
        tk.Button(self.root, text="🏠 Retour", command=self.show_home,
                 bg='#95a5a6', fg='white', font=('Arial', 10)).pack(anchor='nw', padx=10, pady=10)
        
        tk.Label(self.root, text="📊 Statistiques", font=('Arial', 20, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=10)
        
        stats_frame = tk.Frame(self.root, bg='#2c3e50')
        stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Graphique par catégorie
        self.cursor.execute("SELECT category, COUNT(*) FROM items GROUP BY category")
        categories_data = self.cursor.fetchall()
        
        if categories_data:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
            fig.patch.set_facecolor('#2c3e50')
            
            # Graphique en barres
            categories = [row[0] or 'Non défini' for row in categories_data]
            counts = [row[1] for row in categories_data]
            
            ax1.bar(categories, counts, color=['#3498db', '#2ecc71', '#f39c12', '#e74c3c'])
            ax1.set_title('Objets par Catégorie', color='white', fontsize=14, fontweight='bold')
            ax1.set_xlabel('Catégorie', color='white')
            ax1.set_ylabel('Nombre', color='white')
            ax1.tick_params(colors='white')
            ax1.set_facecolor('#34495e')
            
            # Graphique circulaire
            ax2.pie(counts, labels=categories, autopct='%1.1f%%', startangle=90,
                   colors=['#3498db', '#2ecc71', '#f39c12', '#e74c3c'])
            ax2.set_title('Répartition par Catégorie', color='white', fontsize=14, fontweight='bold')
            
            canvas = FigureCanvasTkAgg(fig, master=stats_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def clear_window(self):
        """Efface tous les widgets de la fenêtre"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def __del__(self):
        """Ferme la connexion à la base de données"""
        self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = ClubInventoryApp(root)
    root.mainloop()