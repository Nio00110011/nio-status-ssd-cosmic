#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ==============================================================================
# PROJETO: nio-status-ssd-cosmic
# AUTOR: Enio Alves Borges
# GITHUB: https://github.com/Nio00110011
# DATA: Janeiro de 2026
# LICENÇA: MIT
# DESCRIÇÃO: Monitor de discos para Pop!_OS COSMIC Desktop.
# ==============================================================================

import sys
import os

# --- LÓGICA DE AUTO-SUFICIÊNCIA ---
base_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_path)

import subprocess
import re

try:
    import customtkinter as ctk
except ImportError:
    print("Erro: A biblioteca customtkinter não foi encontrada na pasta do app.")
    sys.exit(1)

class SSDCheckerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Status do Armazenamento - COSMIC")
        self.geometry("650x450")
        
        self.bind("<Escape>", lambda e: self.quit())

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkLabel(self, text="📊 Resumo de Disco", 
                                   font=ctk.CTkFont(size=22, weight="bold"))
        self.header.grid(row=0, column=0, pady=(20, 10))

        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.scroll_frame.columnconfigure(0, weight=1)

        self.atualizar_discos()

        self.btn_sair = ctk.CTkButton(self, text="Beleza", command=self.destroy,
                                      fg_color="#2c3e50", hover_color="#34495e")
        self.btn_sair.grid(row=2, column=0, pady=20)

    def obter_icone(self, mount_point):
        if mount_point == "/": return "🖥️", "Sistema (Root)"
        elif "/home" in mount_point: return "🏠", "Usuário (Home)"
        elif "/media" in mount_point or "/mnt" in mount_point: return "💾", "Disco Externo"
        else: return "💿", "Partição"

    def atualizar_discos(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        try:
            saida = subprocess.check_output(["df", "-h"]).decode("utf-8")
            linhas = saida.split("\n")[1:]
            row = 0
            for linha in linhas:
                partes = re.split(r'\s+', linha)
                if len(partes) < 6 or not partes[0].startswith('/dev/'): continue
                device, tam, usado, disp, uso_per, mount = partes
                icone, tipo = self.obter_icone(mount)
                self.criar_card_disco(row, icone, tipo, mount, tam, disp, uso_per)
                row += 1
        except Exception as e:
            ctk.CTkLabel(self.scroll_frame, text=f"Erro: {e}").pack()

    def criar_card_disco(self, row, icone, tipo, path, total, livre, porcentagem):
        card = ctk.CTkFrame(self.scroll_frame)
        card.grid(row=row, column=0, padx=5, pady=5, sticky="ew")
        card.columnconfigure(1, weight=1)
        lbl_icon = ctk.CTkLabel(card, text=icone, font=ctk.CTkFont(size=30))
        lbl_icon.grid(row=0, column=0, rowspan=2, padx=15, pady=10)
        lbl_info = ctk.CTkLabel(card, text=f"{tipo}: {path}", font=ctk.CTkFont(weight="bold"))
        lbl_info.grid(row=0, column=1, sticky="w", pady=(10, 0))
        lbl_detalhes = ctk.CTkLabel(card, text=f"Total: {total} | Livre: {livre}", font=ctk.CTkFont(size=12))
        lbl_detalhes.grid(row=1, column=1, sticky="w", pady=(0, 10))
        uso_num = int(porcentagem.replace('%', ''))
        progress = ctk.CTkProgressBar(card)
        progress.grid(row=2, column=0, columnspan=2, padx=15, pady=(0, 15), sticky="ew")
        progress.set(uso_num / 100)
        progress.configure(progress_color="#e74c3c" if uso_num > 90 else "#3498db")

if __name__ == "__main__":
    app = SSDCheckerApp()
    app.mainloop()
