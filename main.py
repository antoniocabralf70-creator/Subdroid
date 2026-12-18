import os
import sys
import json
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QFrame, QProgressBar,
    QTabWidget, QTextEdit, QMessageBox, QListWidget, QListWidgetItem
)


APP_NAME = "PC2Android"
VERSION = "0.1"


class PC2Android(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {VERSION}")
        self.resize(960, 680)
        self.setMinimumSize(760, 560)
        self.game_path = None
        self.exe_path = None
        self.analysis = None

        self.setStyleSheet("""
            QMainWindow, QWidget { background: #10141d; color: #edf2fa; font-family: Segoe UI; font-size: 10pt; }
            QTabWidget::pane { border: 1px solid #30394a; border-radius: 8px; }
            QTabBar::tab { background: #1a2230; padding: 11px 18px; margin-right: 4px; border-top-left-radius: 7px; border-top-right-radius: 7px; }
            QTabBar::tab:selected { background: #29384d; color: #ffffff; }
            QFrame#panel { background: #192231; border: 1px solid #303d50; border-radius: 12px; }
            QLabel#title { font-size: 22pt; font-weight: 700; }
            QLabel#muted { color: #aab7ca; }
            QPushButton { background: #2878d0; color: white; border: 0; border-radius: 8px; padding: 10px 15px; font-weight: 600; }
            QPushButton:hover { background: #358ce8; }
            QPushButton:disabled { background: #3b4655; color: #9aa5b4; }
            QPushButton#secondary { background: #303d50; }
            QPushButton#secondary:hover { background: #40516a; }
            QTextEdit, QListWidget { background: #111925; border: 1px solid #354257; border-radius: 8px; padding: 8px; }
            QProgressBar { background: #111925; border: 1px solid #354257; border-radius: 6px; text-align: center; min-height: 18px; }
            QProgressBar::chunk { background: #2878d0; border-radius: 5px; }
        """)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(14)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("PC2ANDROID")
        title.setObjectName("title")
        subtitle = QLabel("Preparador de projetos de jogos para Android")
        subtitle.setObjectName("muted")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()
        version = QLabel("VERSÃO 0.1")
        version.setStyleSheet("background:#24354a; color:#8fc4ff; padding:7px 12px; border-radius:8px; font-weight:700;")
        header.addWidget(version, alignment=Qt.AlignTop)
        layout.addLayout(header)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tabs.addTab(self.build_import_tab(), "Importar jogo")
        self.tabs.addTab(self.build_analysis_tab(), "Análise")
        self.tabs.addTab(self.build_build_tab(), "Compilação")
        mods = QWidget()
        mods_l = QVBoxLayout(mods)
        mods_l.addStretch()
        msg = QLabel("Biblioteca de mods\n\nPlanejada para uma versão futura.")
        msg.setAlignment(Qt.AlignCenter)
        msg.setStyleSheet("font-size:16pt; color:#aab7ca;")
        mods_l.addWidget(msg)
        mods_l.addStretch()
        self.tabs.addTab(mods, "Mods (futuro)")

    def panel(self, layout):
        frame = QFrame()
        frame.setObjectName("panel")
        frame.setLayout(layout)
        return frame

    def build_import_tab(self):
        page = QWidget()
        l = QVBoxLayout(page)
        l.setSpacing(14)

        intro = QLabel("Adicione um jogo que você possui")
        intro.setStyleSheet("font-size:17pt; font-weight:700;")
        l.addWidget(intro)
        desc = QLabel("Escolha a pasta completa do jogo ou selecione o executável principal (.exe).")
        desc.setObjectName("muted")
        l.addWidget(desc)

        self.path_label = QLabel("Nenhum jogo selecionado")
        self.path_label.setWordWrap(True)
        self.path_label.setStyleSheet("font-size:12pt; padding:14px; background:#111925; border:1px dashed #52647d; border-radius:8px;")
        l.addWidget(self.path_label)

        buttons = QHBoxLayout()
        folder_btn = QPushButton("Selecionar pasta do jogo")
        folder_btn.clicked.connect(self.choose_folder)
        exe_btn = QPushButton("Selecionar arquivo .exe")
        exe_btn.setObjectName("secondary")
        exe_btn.clicked.connect(self.choose_exe)
        buttons.addWidget(folder_btn)
        buttons.addWidget(exe_btn)
        l.addLayout(buttons)

        note = QLabel(
            "Importante: os arquivos originais não serão modificados. Use somente jogos e arquivos "
            "que você tem direito de utilizar. Uma cópia de segurança é recomendada."
        )
        note.setObjectName("muted")
        note.setWordWrap(True)
        l.addWidget(note)

        self.selected_summary = QLabel("Depois de selecionar o jogo, clique em Analisar jogo.")
        self.selected_summary.setObjectName("muted")
        l.addWidget(self.selected_summary)
        l.addStretch()
        return page

    def build_analysis_tab(self):
        page = QWidget()
        l = QVBoxLayout(page)
        heading = QLabel("Análise técnica")
        heading.setStyleSheet("font-size:17pt; font-weight:700;")
        l.addWidget(heading)
        self.analysis_text = QTextEdit()
        self.analysis_text.setReadOnly(True)
        self.analysis_text.setPlaceholderText("Selecione um jogo na aba Importar jogo e clique em Analisar jogo.")
        l.addWidget(self.analysis_text)
        row = QHBoxLayout()
        analyze_btn = QPushButton("Analisar jogo")
        analyze_btn.clicked.connect(self.analyze_game)
        row.addWidget(analyze_btn)
        export_btn = QPushButton("Exportar relatório")
        export_btn.setObjectName("secondary")
        export_btn.clicked.connect(self.export_report)
        row.addWidget(export_btn)
        row.addStretch()
        l.addLayout(row)
        return page

    def build_build_tab(self):
        page = QWidget()
        l = QVBoxLayout(page)
        heading = QLabel("Preparação para Android")
        heading.setStyleSheet("font-size:17pt; font-weight:700;")
        l.addWidget(heading)

        info = QLabel(
            "Esta versão inicial faz a análise e prepara um relatório. Ela ainda NÃO converte "
            "automaticamente qualquer .exe em APK. Um port real exige código-fonte, suporte da engine "
            "ou uma camada de compatibilidade específica para aquele jogo."
        )
        info.setWordWrap(True)
        info.setStyleSheet("background:#302a1b; color:#ffdf9b; padding:13px; border-radius:8px;")
        l.addWidget(info)

        self.build_status = QLabel("Aguardando análise do jogo.")
        self.build_status.setObjectName("muted")
        l.addWidget(self.build_status)
        self.progress = QProgressBar()
        self.progress.setValue(0)
        l.addWidget(self.progress)

        self.build_log = QTextEdit()
        self.build_log.setReadOnly(True)
        self.build_log.setPlaceholderText("O registro de preparação aparecerá aqui.")
        l.addWidget(self.build_log)

        row = QHBoxLayout()
        prepare_btn = QPushButton("Preparar projeto")
        prepare_btn.clicked.connect(self.prepare_project)
        row.addWidget(prepare_btn)
        row.addStretch()
        l.addLayout(row)
        return page

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Selecione a pasta do jogo")
        if not folder:
            return
        self.game_path = Path(folder)
        self.exe_path = None
        self.path_label.setText(str(self.game_path))
        self.selected_summary.setText("Pasta selecionada. Agora analise o jogo na aba Análise.")

    def choose_exe(self):
        file, _ = QFileDialog.getOpenFileName(self, "Selecione o executável do jogo", "", "Executáveis (*.exe)")
        if not file:
            return
        self.exe_path = Path(file)
        self.game_path = self.exe_path.parent
        self.path_label.setText(str(self.exe_path))
        self.selected_summary.setText("Executável selecionado. A pasta ao redor será examinada.")

    def analyze_game(self):
        if not self.game_path or not self.game_path.exists():
            QMessageBox.warning(self, "Nenhum jogo", "Selecione uma pasta ou um arquivo .exe primeiro.")
            return

        files = []
        total_size = 0
        try:
            for p in self.game_path.rglob("*"):
                if p.is_file():
                    files.append(p)
                    try:
                        total_size += p.stat().st_size
                    except OSError:
                        pass
        except (PermissionError, OSError) as e:
            QMessageBox.warning(self, "Acesso limitado", f"Não foi possível ler todos os arquivos: {e}")

        names = [p.name.lower() for p in files]
        paths = [str(p).lower() for p in files]
        engine = "Não identificado"
        clues = []

        if any("gameassembly.dll" in n for n in names) or any("unityplayer.dll" in n for n in names):
            engine = "Unity (provável)"
            clues += ["Foram encontrados arquivos característicos do Unity."]
        elif any("ue4" in n or "unreal" in n for n in names) or any("pakchunk" in n for n in names):
            engine = "Unreal Engine (possível)"
            clues += ["Foram encontrados nomes de arquivos associados ao Unreal Engine."]
        elif any(n.endswith(".pck") for n in names) and any("godot" in n for n in names):
            engine = "Godot (possível)"
            clues += ["Foram encontrados indícios de arquivos Godot."]
        elif any(n.endswith(".exe") for n in names):
            clues += ["Foi encontrado um executável Windows, mas isso não identifica a engine."]

        exe_candidates = [p for p in files if p.suffix.lower() == ".exe"]
        dll_count = sum(1 for p in files if p.suffix.lower() == ".dll")
        asset_count = sum(1 for p in files if p.suffix.lower() in {".pak", ".pck", ".bundle", ".assets", ".dat"})
        self.analysis = {
            "analyzed_at": datetime.now().isoformat(timespec="seconds"),
            "folder": str(self.game_path),
            "selected_exe": str(self.exe_path) if self.exe_path else None,
            "engine": engine,
            "file_count": len(files),
            "exe_count": len(exe_candidates),
            "dll_count": dll_count,
            "asset_count": asset_count,
            "total_size_bytes": total_size,
            "clues": clues,
            "exe_candidates": [str(p) for p in exe_candidates[:100]],
        }

        size_gb = total_size / (1024 ** 3)
        report = [
            f"JOGO: {self.game_path.name}",
            f"Pasta: {self.game_path}",
            f"Executável escolhido: {self.exe_path or 'Não especificado'}",
            f"Engine estimada: {engine}",
            "",
            f"Arquivos encontrados: {len(files)}",
            f"Executáveis .exe: {len(exe_candidates)}",
            f"Bibliotecas .dll: {dll_count}",
            f"Possíveis arquivos de dados: {asset_count}",
            f"Tamanho aproximado: {size_gb:.2f} GB",
            "",
            "INDÍCIOS:",
            *(clues or ["Nenhum indício conclusivo encontrado."]),
            "",
            "EXECUTÁVEIS ENCONTRADOS:",
            *[f"- {p.name}" for p in exe_candidates[:40]],
            "",
            "PRÓXIMO PASSO:",
            "Verificar se existe código-fonte ou um caminho de portabilidade específico para esta engine/jogo.",
            "Esta análise é heurística e pode errar; não confirma compatibilidade Android."
        ]
        self.analysis_text.setPlainText("\n".join(report))
        self.build_status.setText(f"Análise concluída: {engine}.")
        self.tabs.setCurrentIndex(1)

    def export_report(self):
        if not self.analysis:
            QMessageBox.information(self, "Sem relatório", "Analise um jogo primeiro.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Salvar relatório", "relatorio_pc2android.json", "JSON (*.json)")
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.analysis, f, ensure_ascii=False, indent=2)
        QMessageBox.information(self, "Relatório salvo", f"Relatório salvo em:\n{path}")

    def prepare_project(self):
        if not self.analysis:
            QMessageBox.warning(self, "Análise necessária", "Analise um jogo antes de preparar o projeto.")
            return
        self.progress.setValue(100)
        self.build_status.setText("Preparação de diagnóstico concluída — APK ainda não gerado.")
        self.build_log.setPlainText(
            "PC2Android v0.1\n"
            "----------------\n"
            "1. Pasta do jogo localizada.\n"
            "2. Arquivos inventariados.\n"
            f"3. Engine estimada: {self.analysis['engine']}.\n"
            "4. Relatório técnico disponível na aba Análise.\n\n"
            "NÃO FOI GERADO APK.\n"
            "Para continuar, será necessário implementar um adaptador específico para o jogo, "
            "obter o código-fonte quando necessário e configurar uma toolchain Android adequada."
        )
        QMessageBox.information(
            self, "Preparação concluída",
            "A análise foi organizada. Esta versão ainda não converte executáveis Windows em APK."
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PC2Android()
    window.show()
    sys.exit(app.exec())
