import requests
import time
from pathlib import Path
import os
import tkinter as tk
from tkinter import messagebox, simpledialog
import subprocess
import math
import shutil

# Configuración
API_URL = "http://localhost:3010"
UPDATE_API_URL = "http://localhost:3002"  # Nuevo endpoint para actualizar puntos
POINTS_API_URL = "http://localhost:3001"  # Endpoint para obtener puntos

class BGamesApp:
    def __init__(self, root):
        self.root = root
        # Buscamos Starbound en varias ubicaciones posibles
        self.starbound_exe = self.find_starbound_executable()

        # Colores estilo cyberpunk/terminal
        self.colors = {
            'bg_dark': '#1a1a2e',
            'bg_panel': '#16213e',
            'bg_button': '#0f3460',
            'bg_hover': '#e94560',
            'text_primary': '#eee',
            'text_secondary': '#bbb',
            'accent': '#f39c12',
            'border': '#34495e',
            'success': '#2ecc71',
            'error': '#e74c3c'
        }

        # Fuentes
        self.font_style = ("Consolas", 10)
        self.title_font = ("Consolas", 12, "bold")
        self.header_font = ("Consolas", 16, "bold")

        self.root.title("LifeSync Games Terminal")
        self.root.geometry("700x500")
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(False, False)

        # Estilos para botones
        self.button_style = {
            "font": self.title_font,
            "bg": self.colors['bg_button'],
            "fg": self.colors['text_primary'],
            "activebackground": self.colors['bg_hover'],
            "activeforeground": self.colors['text_primary'],
            "relief": tk.RAISED,
            "bd": 3,
            "pady": 12,
            "width": 30,
            "cursor": "hand2"
        }
        
        self.player_id = None
        self.username = ""
        self.password = ""
        
        self.create_terminal_interface()

    def find_starbound_executable(self):
        """Busca el ejecutable de Starbound en ubicaciones comunes"""
        # 1. Primero buscamos en el PATH del sistema
        starbound_path = shutil.which("/win32/starbound") or shutil.which("/win64/starbound") or shutil.which("win64/starbound.exe") or shutil.which("win32/starbound.exe")
        if starbound_path:
            return starbound_path

        # 2. Si no está en PATH, probamos rutas comunes de Steam
        common_paths = [
            "D:/SteamLibrary/steamapps/common/Starbound/win32/starbound.exe",
            "D:/SteamLibrary/steamapps/common/Starbound/win64/starbound.exe",
            "C:/Program Files (x86)/Steam/steamapps/common/Starbound/win32/starbound.exe",
            "C:/Program Files (x86)/Steam/steamapps/common/Starbound/win64/starbound.exe",
            os.path.expanduser("~/.steam/steam/steamapps/common/Starbound/starbound"),  # Linux/macOS
            os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Starbound/starbound.app"),  # macOS
        ]

        for path in common_paths:
            if os.path.exists(path):
                return path

        # 3. Si todo falla, devolvemos el nombre genérico
        return "starbound.exe"

    def create_terminal_interface(self):
        # Frame principal con borde
        border_frame = tk.Frame(self.root, bg=self.colors['accent'], relief=tk.RAISED, bd=2)
        border_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Frame de contenido
        self.main_frame = tk.Frame(border_frame, bg=self.colors['bg_dark'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Título principal con estilo terminal
        title_label = tk.Label(
            self.main_frame,
            text="🎮 LifeSync Games en Starbound 🎮",
            font=("Consolas", 18, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent'],
            pady=15
        )
        title_label.pack()

        # Línea separadora superior
        separator = tk.Frame(self.main_frame, height=2, bg=self.colors['accent'])
        separator.pack(fill=tk.X, padx=30, pady=5)

        # Estado actual con panel
        status_panel = tk.Frame(self.main_frame, bg=self.colors['bg_panel'], relief=tk.SUNKEN, bd=2)
        status_panel.pack(fill=tk.X, padx=30, pady=10)
        
        self.status_label = tk.Label(
            status_panel,
            text="⚡ SISTEMA INICIADO - ESPERANDO CREDENCIALES ⚡",
            font=self.title_font,
            bg=self.colors['bg_panel'],
            fg=self.colors['text_primary'],
            pady=10
        )
        self.status_label.pack()

        # Frame para botones principales
        self.button_frame = tk.Frame(self.main_frame, bg=self.colors['bg_dark'])
        self.button_frame.pack(expand=True, fill=tk.BOTH, pady=20)
        
        # Línea separadora inferior
        separator_bottom = tk.Frame(self.main_frame, height=2, bg=self.colors['accent'])
        separator_bottom.pack(fill=tk.X, padx=30, pady=(10, 5))

        # Footer info
        footer_label = tk.Label(
            self.main_frame,
            text="© LifeSync Games - Terminal v3.0",
            font=("Consolas", 8),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_secondary'],
            pady=5
        )
        footer_label.pack()
        
        self.update_interface()

    def update_interface(self):
        # Limpiar botones existentes
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        if not self.username or not self.password:
            self.show_login_screen()
        else:
            self.show_main_terminal()

    def show_login_screen(self):
        self.status_label.config(
            text="🔐 ACCESO RESTRINGIDO - CREDENCIALES REQUERIDAS 🔐",
            fg=self.colors['error']
        )
        
        # Panel central para el botón
        center_panel = tk.Frame(self.button_frame, bg=self.colors['bg_dark'])
        center_panel.pack(expand=True)
        
        btn_login = tk.Button(
            center_panel,
            text="🔐 INICIAR SESION 🔐",
            command=self.ingresar_credenciales,
            **self.button_style
        )
        btn_login.pack(pady=20, padx=50)
        self.add_hover_effect(btn_login)

    def show_main_terminal(self):
        # Mostrar estado de conexión según el player_id
        if self.player_id is None:
            self.status_label.config(
                text=f"⚡ CONECTANDO USUARIO: {self.username.upper()} ⚡",
                fg=self.colors['accent']
            )
        else:
            self.status_label.config(
                text=f"✅ USUARIO {self.username.upper()} CONECTADO ✅",
                fg=self.colors['success']
            )
        
        # Panel principal de control
        control_panel = tk.Frame(self.button_frame, bg=self.colors['bg_dark'])
        control_panel.pack(expand=True, fill=tk.BOTH, padx=20)
        
        # Panel de información del usuario - solo mostrar si el ID no es 0
        if self.player_id is not None and self.player_id != 0:
            info_panel = tk.Frame(control_panel, bg=self.colors['bg_panel'], relief=tk.RAISED, bd=2)
            info_panel.pack(fill=tk.X, pady=(0, 20))
            
            tk.Label(
                info_panel,
                text=f"⚡ SESIÓN ACTIVA: {self.username.upper()} | ID: {self.player_id} ⚡",
                font=self.title_font,
                bg=self.colors['bg_panel'],
                fg=self.colors['accent'],
                pady=8
            ).pack()
        
        # Botón principal de Starbound
        btn_starbound = tk.Button(
            control_panel,
            text="🚀 EJECUTAR STARBOUND 🚀",
            command=self.open_starbound,
            font=("Consolas", 14, "bold"),
            bg=self.colors['success'],
            fg="white",
            activebackground="#27ae60",
            relief=tk.RAISED,
            bd=4,
            pady=18,
            width=30,
            cursor="hand2"
        )
        btn_starbound.pack(pady=10)
        
        # Frame para botones secundarios
        secondary_frame = tk.Frame(control_panel, bg=self.colors['bg_dark'])
        secondary_frame.pack(fill=tk.X, pady=10)
        
        # Botón de puntos - solo mostrar si el jugador está conectado
        if self.player_id is not None:
            btn_points = tk.Button(
                secondary_frame,
                text="💎 GESTIONAR PUNTOS 💎",
                command=self.show_points,
                **self.button_style
            )
            btn_points.pack(pady=5)
            self.add_hover_effect(btn_points)
        
        # Botón de desconectar
        btn_disconnect = tk.Button(
            secondary_frame,
            text="🔒 CERRAR SESIÓN 🔒",
            command=self.disconnect,
            font=self.title_font,
            bg=self.colors['error'],
            fg=self.colors['text_primary'],
            activebackground="#c0392b",
            relief=tk.RAISED,
            bd=3,
            pady=12,
            width=30,
            cursor="hand2"
        )
        btn_disconnect.pack(pady=10)
        
        # Efectos hover
        self.add_hover_effect(btn_starbound)
        self.add_hover_effect(btn_disconnect)

    def ingresar_credenciales(self):
        cred_dialog = tk.Toplevel(self.root)
        cred_dialog.title("Login")
        cred_dialog.geometry("450x450")
        cred_dialog.resizable(False, False)
        cred_dialog.configure(bg=self.colors['bg_dark'])

        # Frame principal con borde
        border_frame = tk.Frame(cred_dialog, bg=self.colors['accent'], relief=tk.RAISED, bd=2)
        border_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Frame de contenido
        content_frame = tk.Frame(border_frame, bg=self.colors['bg_dark'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # Centrar la ventana
        self.center_window(cred_dialog)

        # Título
        tk.Label(content_frame, text="🔐 Ingreso a LifeSync Games 🔐", 
            font=("Consolas", 14, "bold"),
            bg=self.colors['bg_dark'], 
            fg=self.colors['accent']).pack(pady=20)
        
        # Línea separadora
        separator = tk.Frame(content_frame, height=2, bg=self.colors['accent'])
        separator.pack(fill=tk.X, padx=30, pady=10)

        # Estilo para los campos de entrada
        entry_style = {
            "font": self.title_font,
            "bg": self.colors['bg_panel'],
            "fg": self.colors['text_primary'],
            "insertbackground": self.colors['accent'],
            "relief": tk.SUNKEN,
            "bd": 2,
            "highlightthickness": 1,
            "highlightcolor": self.colors['accent']
        }

        # Etiqueta de instrucciones
        tk.Label(content_frame, text="INGRESE SUS CREDENCIALES DE ACCESO", 
            font=self.title_font, 
            bg=self.colors['bg_dark'], 
            fg=self.colors['text_primary']).pack(pady=(10, 20))
        
        # Campo Usuario
        tk.Label(content_frame, text="▶ USUARIO:", 
            font=self.title_font,
            bg=self.colors['bg_dark'], 
            fg=self.colors['text_primary']).pack(anchor='w', padx=60)
        
        user_entry = tk.Entry(content_frame, width=25, **entry_style)
        user_entry.pack(pady=(5, 15), padx=60)
        
        # Campo Contraseña
        tk.Label(content_frame, text="▶ CONTRASEÑA:", 
            font=self.title_font,
            bg=self.colors['bg_dark'], 
            fg=self.colors['text_primary']).pack(anchor='w', padx=60)
        
        pwd_entry = tk.Entry(content_frame, width=25, show='*', **entry_style)
        pwd_entry.pack(pady=(5, 20), padx=60)
        
        # Función para guardar credenciales y conectar directamente
        def login_and_connect():
            username = user_entry.get()
            password = pwd_entry.get()
            
            if not username or not password:
                messagebox.showwarning("Error de Validación", "Complete todos los campos requeridos")
                return
            
            # Guardar credenciales temporalmente
            temp_username = username
            temp_password = password
            
            try:
                # Intentar conectar con el servidor
                url = f"{API_URL}/player/{temp_username}/{temp_password}"
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                
                response_data = response.json()
                
                if isinstance(response_data, int):
                    # Conexión exitosa
                    self.username = temp_username
                    self.password = temp_password
                    self.player_id = response_data
                    
                    cred_dialog.destroy()
                    self.update_interface()
                    self.verify_connection()
                    messagebox.showinfo("LifeSync Games", "¡Bienvenido a LifeSync Games!")
                else:
                    messagebox.showerror("LifeSync Games", "Credenciales inválidas")
                    
            except requests.RequestException:
                messagebox.showerror("LifeSync Games", "Verifique las credenciales y su conexion.")
        
        # Botón Iniciar Sesión
        btn_login = tk.Button(
            content_frame,
            text="💾 INICIAR SESION 💾",
            command=login_and_connect,
            **self.button_style
        )
        btn_login.pack(pady=20)
        
        # Agregar efecto hover al botón
        self.add_hover_effect(btn_login)
        
        # Hacer que Enter también guarde las credenciales
        def on_enter(event):
            login_and_connect()
        
        user_entry.bind('<Return>', on_enter)
        pwd_entry.bind('<Return>', on_enter)
        
        # Enfocar el primer campo
        user_entry.focus()

    def verify_connection(self):
        if self.player_id is None:
            return
        
        try:
            url = f"{API_URL}/players/{self.player_id}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            if data:
                name = data[0].get("name", "Desconocido")
                result = {"status": "success", "message": f"Jugador conectado: {name}"}
            else:
                result = {"status": "error", "message": "ID no válido"}
        except requests.RequestException as e:
            result = {"status": "error", "message": f"Error de conexión: {e}"}

    def open_starbound(self):
        
        try:
            if self.starbound_exe and os.path.exists(self.starbound_exe):
                subprocess.Popen([self.starbound_exe])
                messagebox.showinfo("Sistema Ejecutado", "Starbound iniciado correctamente")
            else:
                error_msg = f"No se encontró Starbound en: {self.starbound_exe}"
                messagebox.showerror("Error del Sistema", 
                    f"{error_msg}\n\n"
                    "Posibles soluciones:\n"
                    "1. Asegúrate de que Starbound está instalado\n"
                    "2. Ejecuta este programa como administrador\n"
                    "3. Configura la ruta manualmente")
        except Exception as e:
            error_msg = f"Error al ejecutar Starbound: {e}"
            messagebox.showerror("Error Crítico", error_msg)

    def update_player_attribute(self, attribute_id, new_value):
        """
        Actualiza un atributo específico del jugador usando el endpoint PUT
        """
        try:
            url = f"{UPDATE_API_URL}/player_attributes_single"
            payload = {
                "id_player": str(self.player_id),
                "id_attributes": attribute_id,
                "new_data": new_value
            }
            
            response = requests.put(url, json=payload, timeout=10)
            response.raise_for_status()
            
            return True, "Actualización exitosa"
        
        except requests.RequestException as e:
            return False, f"Error al actualizar: {str(e)}"

    def show_points(self):
        if self.player_id is None:
            messagebox.showerror("LifeSync Games", "Inicia sesion primero")
            return
        
        # Ventana de puntos con estilo terminal
        points_window = tk.Toplevel(self.root)
        points_window.title("Bodega de Puntos")
        points_window.geometry("650x600")
        points_window.configure(bg=self.colors['bg_dark'])
        points_window.resizable(False, False)
        
        # Frame principal con borde
        border_frame = tk.Frame(points_window, bg=self.colors['accent'], relief=tk.RAISED, bd=2)
        border_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Frame de contenido
        content_frame = tk.Frame(border_frame, bg=self.colors['bg_dark'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        self.center_window(points_window)
        
        # Título
        tk.Label(
            content_frame,
            text="💎 GESTION DE PUNTOS 💎",
            font=("Consolas", 16, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent']
        ).pack(pady=15)
        
        # Línea separadora
        separator = tk.Frame(content_frame, height=2, bg=self.colors['accent'])
        separator.pack(fill=tk.X, padx=30, pady=10)
        
        try:
            # Obtener puntos del servidor
            url = f"{POINTS_API_URL}/player_all_attributes/{self.player_id}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            attributes_data = {}
            total = 0
            
            for atributo in data:
                id_attr = atributo.get("id_attributes")
                nombre = atributo.get("name", "Desconocido")
                valor = int(atributo.get("data", 0))
                attributes_data[id_attr] = {
                    "name": nombre,
                    "value": valor
                }
                total += valor
            
            # Panel de información
            info_panel = tk.Frame(content_frame, bg=self.colors['bg_panel'], relief=tk.RAISED, bd=2)
            info_panel.pack(fill=tk.X, padx=30, pady=10)
            
            # Total de puntos
            tk.Label(
                info_panel,
                text=f"⚡ TOTAL DE PUNTOS: {total:,} ⚡",
                font=("Consolas", 14, "bold"),
                bg=self.colors['bg_panel'],
                fg=self.colors['accent'],
                pady=10
            ).pack()
            
            # Frame scrollable para detalles
            details_frame = tk.Frame(content_frame, bg=self.colors['bg_dark'])
            details_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
            
            # Lista de puntos por categoría
            for attr_id, attr_info in attributes_data.items():
                attr_panel = tk.Frame(details_frame, bg=self.colors['bg_panel'], relief=tk.SUNKEN, bd=1)
                attr_panel.pack(fill=tk.X, pady=2)
                
                tk.Label(
                    attr_panel,
                    text=f"▶ {attr_info['name']}: {attr_info['value']:,} pts",
                    font=self.title_font,
                    bg=self.colors['bg_panel'],
                    fg=self.colors['text_primary'],
                    anchor='w',
                    padx=10,
                    pady=5
                ).pack(fill=tk.X)
            
            if total > 0:
                # Panel de canje
                exchange_panel = tk.Frame(content_frame, bg=self.colors['bg_panel'], relief=tk.RAISED, bd=2)
                exchange_panel.pack(fill=tk.X, padx=30, pady=15)
                
                tk.Label(
                    exchange_panel,
                    text="🔄 SISTEMA DE CANJE 🔄",
                    font=self.title_font,
                    bg=self.colors['bg_panel'],
                    fg=self.colors['accent'],
                    pady=10
                ).pack()
                
                tk.Label(
                    exchange_panel,
                    text="Cantidad de puntos a canjear:",
                    font=self.title_font,
                    bg=self.colors['bg_panel'],
                    fg=self.colors['text_primary']
                ).pack(pady=(0, 5))
                
                # Campo de entrada
                self.points_entry = tk.Entry(
                    exchange_panel,
                    font=self.title_font,
                    width=20,
                    justify=tk.CENTER,
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_primary'],
                    insertbackground=self.colors['accent'],
                    relief=tk.SUNKEN,
                    bd=2
                )
                self.points_entry.pack(pady=10)
                
                # Botón de canje
                btn_exchange = tk.Button(
                    exchange_panel,
                    text="🔄 CONFIRMAR CANJE 🔄",
                    command=lambda: self.exchange_points_with_api(attributes_data, total, points_window),
                    **self.button_style
                )
                btn_exchange.pack(pady=15)
                self.add_hover_effect(btn_exchange)
        
        except requests.RequestException:
            error_panel = tk.Frame(content_frame, bg=self.colors['bg_panel'], relief=tk.RAISED, bd=2)
            error_panel.pack(fill=tk.X, padx=30, pady=20)
            
            tk.Label(
                error_panel,
                text="❌ ERROR DE CONEXIÓN CON SERVIDOR ❌",
                font=self.title_font,
                bg=self.colors['bg_panel'],
                fg=self.colors['error'],
                pady=15
            ).pack()

    def exchange_points_with_api(self, attributes_data, total, window):
        """
        Canjear puntos usando la API para actualizar efectivamente
        """
        try:
            cantidad = int(self.points_entry.get())
            if cantidad <= 0 or cantidad > total:
                messagebox.showerror("LifeSync Games", f"Por favor ingrese un número entre 1 y {total}")
                window.destroy()
                return
            
            # Calcular distribución del gasto
            gasto_por_atributo = self.calculate_point_distribution(attributes_data, cantidad)
            
            # Actualizar cada atributo en el servidor
            update_successful = True
            failed_updates = []
            
            for attr_id, gasto in gasto_por_atributo.items():
                if gasto > 0:
                    current_value = attributes_data[attr_id]["value"]
                    new_value = current_value - gasto
                    
                    success, message = self.update_player_attribute(attr_id, new_value)
                    
                    if not success:
                        update_successful = False
                        failed_updates.append(f"{attributes_data[attr_id]['name']}: {message}")
            
            if update_successful:
                # Registrar el canje
                self.generate_exchange_file(cantidad, gasto_por_atributo, attributes_data)
                self.update_points_file(cantidad)
                
                messagebox.showinfo("LifeSync Games", f"¡Se canjearon {cantidad} puntos correctamente!\n")
                window.destroy()
            else:
                error_msg = "Fallos en actualización:\n" + "\n".join(failed_updates)
                messagebox.showerror("Error del Sistema", error_msg)
        
        except ValueError:
            messagebox.showerror("LifeSync Games", "Ingrese un número válido para realizar el canje")
            window.destroy()
        except Exception as e:
            messagebox.showerror("Error Crítico", f"Error inesperado: {str(e)}")

    def calculate_point_distribution(self, attributes_data, cantidad_a_gastar):
        """
        Calcula cómo distribuir el gasto de puntos entre los atributos
        """
        gasto_por_atributo = {}
        total_puntos = sum(attr["value"] for attr in attributes_data.values())
        cantidad_restante = cantidad_a_gastar
        
        # Distribución proporcional
        for attr_id, attr_info in attributes_data.items():
            if cantidad_restante <= 0:
                break
            
            valor_actual = attr_info["value"]
            if valor_actual <= 0:
                continue
            
            # Calcular proporción y gasto
            proporcion = valor_actual / total_puntos
            gasto = min(int(cantidad_a_gastar * proporcion), valor_actual, cantidad_restante)
            
            if gasto > 0:
                gasto_por_atributo[attr_id] = gasto
                cantidad_restante -= gasto
        
        # Si queda cantidad por distribuir (por redondeo), agregarla al atributo con más puntos
        if cantidad_restante > 0:
            attr_max = max(attributes_data.keys(), 
                          key=lambda x: attributes_data[x]["value"] - gasto_por_atributo.get(x, 0))
            
            if attributes_data[attr_max]["value"] - gasto_por_atributo.get(attr_max, 0) >= cantidad_restante:
                gasto_por_atributo[attr_max] = gasto_por_atributo.get(attr_max, 0) + cantidad_restante
        
        return gasto_por_atributo

    def generate_exchange_file(self, puntos_gastados, gasto_por_atributo, attributes_data):
        """
        Generar archivo de log del canje
        """
        try:
            fecha = time.strftime("%Y-%m-%d %H:%M:%S")
            
            with open("canjeLog.txt", "a", encoding="utf-8") as f:
                f.write(f"\n{fecha} - Canjeados: {puntos_gastados} puntos (Player ID: {self.player_id})\n")
                for attr_id, gasto in gasto_por_atributo.items():
                    if gasto > 0:
                        attr_name = attributes_data[attr_id]["name"]
                        f.write(f"  {attr_name} (ID:{attr_id}): -{gasto}\n")
                f.write("-------------------------------------------\n")
        except Exception:
            pass

    def update_points_file(self, puntos_canjeados):
        try:
            archivo = "ptscanje.txt"
            total_actual = 0
            
            # Diccionario de sustitución
            sustituciones = {
                '1': 'Y',
                '2': 'F',
                '3': '|',
                '4': '$',
                '5': '?',
                '6': 'X',
                '7': '[',
                '8': ']',
                '9': '=>',
                '0': '*'
            }
            
            # Crear diccionario inverso para desencriptar
            sustituciones_inversas = {v: k for k, v in sustituciones.items()}
            
            # Leer el archivo si existe
            if os.path.exists(archivo):
                with open(archivo, "r", encoding="utf-8") as f:
                    contenido = f.read().strip()
                    
                try:
                    # Desencriptar el contenido
                    desencriptado = ''
                    i = 0
                    while i < len(contenido):
                        if i + 1 < len(contenido) and contenido[i:i+2] == '=>':
                            desencriptado += '9'
                            i += 2
                        else:
                            simbolo_actual = contenido[i]
                            if simbolo_actual in sustituciones_inversas:
                                desencriptado += sustituciones_inversas[simbolo_actual]
                            i += 1
                    
                    total_actual = int(desencriptado) if desencriptado else 0
                    
                except ValueError:
                    total_actual = 0
            
            nuevo_total = total_actual + puntos_canjeados
            
            # Encriptar el nuevo total
            encriptado = ''
            for digito in str(nuevo_total):
                encriptado += sustituciones[digito]
            
            # Escribir el archivo
            with open(archivo, "w", encoding="utf-8") as f:
                f.write(encriptado)
                
        except Exception:
            pass

    def reset_credentials(self):
        self.username = ""
        self.password = ""
        self.player_id = None
        self.update_interface()

    def disconnect(self):
        self.reset_credentials()

    def add_hover_effect(self, button):
        original_bg = button.cget('bg')
        
        def on_enter(event):
            button.configure(bg=self.colors['bg_hover'])
        
        def on_leave(event):
            button.configure(bg=original_bg)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def center_window(self, window):
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'+{x}+{y}')

def main():
    root = tk.Tk()
    app = BGamesApp(root)
    app.center_window(root)
    root.mainloop()

if __name__ == "__main__":
    main()