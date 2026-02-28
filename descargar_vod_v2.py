#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==================================================
🎬 DESCARGADOR PROFESIONAL by KristoTeVe
==================================================
Versión: 5.0 - TODO INCLUIDO (Solución definitiva)
Creador: KristoTeVe
© 2024 - Todos los derechos reservados
==================================================
"""

import os
import sys
import tempfile
import shutil
import subprocess
import threading
import queue
import time
import re
import webbrowser
import base64
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# ========== ARCHIVOS EMBEBIDOS EN BASE64 (se llenan al compilar) ==========
ARIA2C_BASE64 = None
FFMPEG_BASE64 = None
FFPROBE_BASE64 = None
YTDLP_BASE64 = None

class DescargadorProfesional:
    def __init__(self, root):
        self.root = root
        self.root.title("Descargador Profesional by KristoTeVe")
        self.root.geometry("900x700")
        
        # Centrar ventana
        self._centrar_ventana()
        
        # Variables de control
        self.descarga_activa = False
        self.proceso_descarga = None
        self.cola_mensajes = queue.Queue()
        
        # Configurar directorios
        self._configurar_directorios()
        
        # Extraer recursos
        self._extraer_recursos()
        
        # Configurar PATH
        self._configurar_path()
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Verificar todo
        self._verificar_todo()
        
        # Procesar cola
        self._procesar_cola()
        
        # Mostrar créditos
        self._mostrar_creditos()
    
    def _centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        ancho = 900
        alto = 700
        x = (self.root.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto // 2)
        self.root.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def _configurar_directorios(self):
        """Configura los directorios necesarios"""
        # Directorio base (donde está el .exe)
        if getattr(sys, 'frozen', False):
            self.directorio_base = Path(sys.executable).parent
        else:
            self.directorio_base = Path(__file__).parent
        
        # Directorios de trabajo
        self.directorio_descargas = self.directorio_base / "descargas"
        self.directorio_bin = self.directorio_base / "bin"
        
        # Crear directorios
        self.directorio_descargas.mkdir(exist_ok=True)
        self.directorio_bin.mkdir(exist_ok=True)
        
        # Si estamos en --onefile, los recursos están en _MEIPASS
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            self.directorio_recursos = Path(sys._MEIPASS)
        else:
            self.directorio_recursos = self.directorio_base
        
        self._loguear(f"📂 Directorio base: {self.directorio_base}", "info")
        self._loguear(f"📂 Recursos: {self.directorio_recursos}", "info")
    
    def _extraer_recursos(self):
        """Extrae los recursos desde el ejecutable o desde base64"""
        recursos = [
            ("aria2c.exe", ARIA2C_BASE64),
            ("ffmpeg.exe", FFMPEG_BASE64),
            ("ffprobe.exe", FFPROBE_BASE64),
            ("yt-dlp.exe", YTDLP_BASE64)
        ]
        
        for nombre, data_base64 in recursos:
            ruta_destino = self.directorio_bin / nombre
            
            # Si ya existe, no hacer nada
            if ruta_destino.exists():
                continue
            
            # Buscar en directorio de recursos (_MEIPASS)
            ruta_origen = self.directorio_recursos / nombre
            if ruta_origen.exists():
                try:
                    shutil.copy2(ruta_origen, ruta_destino)
                    self._loguear(f"✅ {nombre} copiado desde recursos", "exito")
                    continue
                except Exception as e:
                    self._loguear(f"⚠️ Error copiando {nombre}: {e}", "error")
            
            # Si no, extraer desde base64
            if data_base64 and data_base64 != "None":
                try:
                    data = base64.b64decode(data_base64)
                    ruta_destino.write_bytes(data)
                    self._loguear(f"✅ {nombre} extraído desde base64", "exito")
                except Exception as e:
                    self._loguear(f"❌ Error extrayendo {nombre}: {e}", "error")
    
    def _configurar_path(self):
        """Añade el directorio bin al PATH"""
        os.environ["PATH"] = str(self.directorio_bin) + os.pathsep + os.environ["PATH"]
        
        # Variable para yt-dlp
        ffmpeg_path = self.directorio_bin / "ffmpeg.exe"
        if ffmpeg_path.exists():
            os.environ["YTDLP_FFMPEG_LOCATION"] = str(ffmpeg_path)
    
    def _verificar_todo(self):
        """Verifica que todos los recursos estén disponibles"""
        yt_dlp_path = self.directorio_bin / "yt-dlp.exe"
        if yt_dlp_path.exists():
            self._loguear("✅ yt-dlp encontrado", "exito")
        else:
            self._loguear("❌ yt-dlp NO encontrado", "error")
        
        aria2c_path = self.directorio_bin / "aria2c.exe"
        if aria2c_path.exists():
            self._loguear("✅ aria2c encontrado", "exito")
        else:
            self._loguear("⚠️ aria2c NO encontrado (usando modo nativo)", "advertencia")
        
        ffmpeg_path = self.directorio_bin / "ffmpeg.exe"
        if ffmpeg_path.exists():
            self._loguear("✅ ffmpeg encontrado", "exito")
        else:
            self._loguear("⚠️ ffmpeg NO encontrado (sin merge)", "advertencia")
    
    def _crear_interfaz(self):
        """Crea la interfaz gráfica"""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(
            title_frame,
            text="🎬 Descargador Profesional",
            font=("Segoe UI", 20, "bold"),
            foreground="#2c3e50"
        ).pack()
        
        ttk.Label(
            title_frame,
            text="by KristoTeVe © 2024",
            font=("Segoe UI", 10),
            foreground="#8e44ad"
        ).pack()
        
        # URL
        url_frame = ttk.LabelFrame(main_frame, text="📌 URL del video", padding="10")
        url_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.url_entry = ttk.Entry(url_frame, width=80, font=("Segoe UI", 10))
        self.url_entry.pack(fill=tk.X, pady=5)
        self.url_entry.focus()
        
        # Nombre archivo
        nombre_frame = ttk.Frame(main_frame)
        nombre_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(nombre_frame, text="Nombre del archivo:").pack(side=tk.LEFT, padx=(0, 10))
        self.nombre_entry = ttk.Entry(nombre_frame, width=50)
        self.nombre_entry.pack(side=tk.LEFT)
        ttk.Label(nombre_frame, text="(opcional)", font=("Segoe UI", 8), foreground="gray").pack(side=tk.LEFT, padx=5)
        
        # Configuración
        config_frame = ttk.LabelFrame(main_frame, text="⚙️ Configuración", padding="10")
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Tipo
        tipo_frame = ttk.Frame(config_frame)
        tipo_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(tipo_frame, text="Tipo:").pack(side=tk.LEFT, padx=(0, 20))
        self.tipo_var = tk.StringVar(value="video")
        ttk.Radiobutton(tipo_frame, text="🎬 Video", variable=self.tipo_var, value="video").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(tipo_frame, text="🎵 Audio", variable=self.tipo_var, value="audio").pack(side=tk.LEFT, padx=5)
        
        # Método
        metodo_frame = ttk.Frame(config_frame)
        metodo_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(metodo_frame, text="Método:").pack(side=tk.LEFT, padx=(0, 20))
        self.metodo_var = tk.StringVar(value="aria2")
        ttk.Radiobutton(metodo_frame, text="🚀 Aria2c", variable=self.metodo_var, value="aria2").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(metodo_frame, text="⚡ Nativo", variable=self.metodo_var, value="nativo").pack(side=tk.LEFT, padx=5)
        
        # Botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.descargar_btn = ttk.Button(btn_frame, text="🚀 INICIAR DESCARGA", command=self._iniciar_descarga, width=20)
        self.descargar_btn.pack(side=tk.LEFT, padx=5)
        
        self.cancelar_btn = ttk.Button(btn_frame, text="⏹️ CANCELAR", command=self._cancelar_descarga, width=15, state=tk.DISABLED)
        self.cancelar_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(btn_frame, text="📁 ABRIR CARPETA", command=self._abrir_carpeta, width=15).pack(side=tk.RIGHT, padx=5)
        
        # Barra de progreso
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate', length=400)
        self.progress_bar.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))
        
        self.porcentaje_label = ttk.Label(progress_frame, text="0%", font=("Segoe UI", 10, "bold"), width=8)
        self.porcentaje_label.pack(side=tk.RIGHT)
        
        # Log
        log_frame = ttk.LabelFrame(main_frame, text="📋 Consola", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, font=("Consolas", 9), height=15)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Tags de color
        self.log_text.tag_config("error", foreground="#e74c3c")
        self.log_text.tag_config("exito", foreground="#27ae60")
        self.log_text.tag_config("info", foreground="#3498db")
        self.log_text.tag_config("credito", foreground="#8e44ad", font=("Consolas", 9, "bold"))
        self.log_text.tag_config("advertencia", foreground="#f39c12")
        
        # Estado
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="✅ Listo")
        self.status_label.pack(side=tk.LEFT)
        
        self.ruta_label = ttk.Label(status_frame, text=f"📂 {self.directorio_descargas}", font=("Segoe UI", 8), foreground="gray")
        self.ruta_label.pack(side=tk.RIGHT)
    
    def _mostrar_creditos(self):
        """Muestra los créditos"""
        self._loguear("="*60, "credito")
        self._loguear("DESCARGADOR PROFESIONAL v5.0", "credito")
        self._loguear("by KristoTeVe © 2024", "credito")
        self._loguear("="*60, "credito")
        self._loguear("✓ TODO INCLUIDO: aria2c, ffmpeg, yt-dlp", "credito")
        self._loguear("="*60 + "\n", "credito")
    
    def _loguear(self, mensaje, tipo="normal"):
        """Añade mensaje al log"""
        def insertar():
            timestamp = datetime.now().strftime("%H:%M:%S")
            linea = f"[{timestamp}] {mensaje}\n"
            self.log_text.insert(tk.END, linea)
            
            if tipo in self.log_text.tag_names():
                inicio = self.log_text.index("end-2c linestart")
                fin = self.log_text.index("end-1c")
                self.log_text.tag_add(tipo, inicio, fin)
            
            self.log_text.see(tk.END)
        
        self.root.after(0, insertar)
    
    def _iniciar_descarga(self):
        """Inicia la descarga"""
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Ingresa una URL")
            return
        
        # Verificar que yt-dlp existe
        yt_dlp_path = self.directorio_bin / "yt-dlp.exe"
        if not yt_dlp_path.exists():
            messagebox.showerror("Error", "❌ yt-dlp no encontrado")
            return
        
        self.descarga_activa = True
        self.descargar_btn.config(state=tk.DISABLED)
        self.cancelar_btn.config(state=tk.NORMAL)
        self.progress_bar.start(10)
        
        thread = threading.Thread(target=self._ejecutar_descarga, args=(url,), daemon=True)
        thread.start()
    
    def _ejecutar_descarga(self, url):
        """Ejecuta la descarga"""
        try:
            nombre = self.nombre_entry.get().strip()
            if not nombre:
                nombre = f"video_{int(time.time())}"
            nombre = re.sub(r'[<>:"/\\|?*]', '', nombre)
            
            tipo = self.tipo_var.get()
            metodo = self.metodo_var.get()
            
            self._loguear("="*60, "info")
            self._loguear(f"URL: {url}", "info")
            self._loguear(f"Nombre: {nombre}", "info")
            
            # Comando base
            yt_dlp_path = self.directorio_bin / "yt-dlp.exe"
            cmd = [
                str(yt_dlp_path),
                "--no-playlist",
                "-o", str(self.directorio_descargas / f"{nombre}.%(ext)s"),
                "--newline",
                "--progress",
                "--retries", "10"
            ]
            
            # Método
            aria2c_path = self.directorio_bin / "aria2c.exe"
            if metodo == "aria2" and aria2c_path.exists():
                cmd.extend([
                    "--external-downloader", str(aria2c_path),
                    "--external-downloader-args", "-x 8 -s 8 -k 1M",
                    "--buffer-size", "16K"
                ])
                self._loguear("🚀 Usando aria2c", "exito")
            else:
                cmd.extend(["--concurrent-fragments", "6"])
                self._loguear("⚡ Usando modo nativo", "info")
            
            # Tipo
            if tipo == "audio":
                cmd.extend(["-x", "--audio-format", "mp3"])
                self._loguear("🎵 Modo audio", "info")
            else:
                cmd.extend(["-f", "best[ext=mp4]/bestvideo+bestaudio/best"])
                self._loguear("🎬 Modo video", "info")
            
            # ffmpeg
            ffmpeg_path = self.directorio_bin / "ffmpeg.exe"
            if ffmpeg_path.exists():
                cmd.extend(["--ffmpeg-location", str(self.directorio_bin)])
                self._loguear("✅ ffmpeg disponible", "exito")
            
            cmd.append(url)
            
            # Ejecutar
            self.proceso_descarga = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                encoding='utf-8',
                errors='replace'
            )
            
            for line in self.proceso_descarga.stdout:
                if not self.descarga_activa:
                    self.proceso_descarga.terminate()
                    break
                
                self._loguear(line.rstrip())
                
                # Porcentaje
                match = re.search(r'(\d+\.?\d*)%', line)
                if match:
                    self.root.after(0, lambda p=match.group(1): self.porcentaje_label.config(text=f"{p}%"))
            
            codigo = self.proceso_descarga.wait()
            
            if codigo == 0 and self.descarga_activa:
                self._loguear("\n✅ DESCARGA COMPLETADA", "exito")
                messagebox.showinfo("Éxito", "Descarga completada")
            elif not self.descarga_activa:
                self._loguear("\n⏸️ Cancelada", "info")
            else:
                self._loguear(f"\n❌ Error (código {codigo})", "error")
        
        except Exception as e:
            self._loguear(f"\n❌ Error: {e}", "error")
        
        finally:
            self.descarga_activa = False
            self.root.after(0, self._finalizar_descarga)
    
    def _cancelar_descarga(self):
        """Cancela la descarga"""
        if self.proceso_descarga and self.descarga_activa:
            self.descarga_activa = False
            self.proceso_descarga.terminate()
            self._loguear("\n⏸️ Cancelando...", "info")
    
    def _finalizar_descarga(self):
        """Finaliza la descarga"""
        self.progress_bar.stop()
        self.descargar_btn.config(state=tk.NORMAL)
        self.cancelar_btn.config(state=tk.DISABLED)
        self.status_label.config(text="✅ Listo")
    
    def _abrir_carpeta(self):
        """Abre la carpeta de descargas"""
        try:
            os.startfile(self.directorio_descargas)
        except:
            webbrowser.open(str(self.directorio_descargas))
    
    def _procesar_cola(self):
        """Procesa la cola de mensajes"""
        try:
            while True:
                mensaje, tipo = self.cola_mensajes.get_nowait()
                self._loguear(mensaje, tipo)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self._procesar_cola)

def main():
    try:
        root = tk.Tk()
        app = DescargadorProfesional(root)
        
        def on_closing():
            if app.descarga_activa:
                if messagebox.askyesno("Confirmar", "¿Cancelar descarga y salir?"):
                    app._cancelar_descarga()
                    time.sleep(0.5)
                    root.destroy()
            else:
                root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()
        
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)

if __name__ == "__main__":
    main()