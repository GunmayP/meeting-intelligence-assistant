from PyQt6.QtWidgets import (
    QWidget, QPushButton, QVBoxLayout, QApplication,
    QTextEdit, QLineEdit, QLabel, QHBoxLayout,
    QSystemTrayIcon, QMenu
)
from PyQt6.QtCore import Qt, QPoint, pyqtSignal, QPropertyAnimation, QEasingCurve, QTimer
from PyQt6.QtGui import QFont, QIcon, QAction, QColor, QPixmap, QPainter, QBrush
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
import sys
import threading
import math

from core.system_audio_recorder import SystemAudioRecorder
from services.transcription_service import TranscriptionService
from services.llm_service import LLMService


class FloatingAssistant(QWidget):

    process_finished = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.recorder = SystemAudioRecorder()
        self.transcriber = TranscriptionService()
        self.llm = LLMService()

        self.is_recording = False
        self.oldPos = None
        self.wave_phase = 0

        self.init_ui()
        self.init_tray()
        self.animate_fade_in()

        self.process_finished.connect(self.reset_button)

    # ================= UI =================

    def init_ui(self):
        self.setFixedSize(460, 700)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setStyleSheet("background-color: #f5f7fb; border-radius: 20px;")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(10)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # HEADER
        header = QWidget()
        header.setFixedHeight(100)
        header.setStyleSheet("""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #5f9cff,
                stop:1 #7b61ff
            );
            border-radius: 15px;
        """)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)

        title_layout = QVBoxLayout()

        title = QLabel("Meeting Intelligence")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")

        subtitle = QLabel("Enterprise Offline AI")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: rgba(255,255,255,0.85);")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(35, 35)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,0.2);
                color: white;
                border-radius: 17px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.4);
            }
        """)
        close_btn.clicked.connect(self.hide_to_tray)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        header.setLayout(header_layout)

        main_layout.addWidget(header)

        # RECORD BUTTON
        self.record_button = QPushButton("Start Recording")
        self.record_button.setFixedHeight(55)
        self.record_button.setFont(QFont("Arial", 12))
        self.record_button.setStyleSheet(self.start_style())
        self.record_button.clicked.connect(self.toggle_recording)

        main_layout.addWidget(self.record_button)

        # WAVEFORM
        self.wave_label = QLabel()
        self.wave_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.wave_label.setFixedHeight(40)
        self.wave_label.setStyleSheet("color: #5f9cff; font-size: 18px;")
        main_layout.addWidget(self.wave_label)

        # CHAT DISPLAY
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: white;
                color: #222;
                border-radius: 12px;
                padding: 12px;
                border: 1px solid #e2e6f0;
                font-size: 13px;
            }
        """)
        main_layout.addWidget(self.chat_display)

        # CHAT INPUT
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Ask about past meetings...")
        self.chat_input.setFixedHeight(45)
        self.chat_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                color: #222;
                border-radius: 22px;
                padding-left: 15px;
                border: 1px solid #d8def0;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #5f9cff;
            }
        """)
        self.chat_input.returnPressed.connect(self.handle_chat)
        main_layout.addWidget(self.chat_input)

        self.setLayout(main_layout)

        # WAVE TIMER
        self.wave_timer = QTimer()
        self.wave_timer.timeout.connect(self.update_wave)

    # ================= STYLES =================

    def start_style(self):
        return """
            QPushButton {
                background-color: #5f9cff;
                color: white;
                border-radius: 15px;
            }
            QPushButton:hover {
                background-color: #4a85e8;
            }
        """

    def stop_style(self):
        return """
            QPushButton {
                background-color: #ff4d4f;
                color: white;
                border-radius: 15px;
            }
        """

    # ================= FADE ANIMATION =================

    def animate_fade_in(self):
        self.setWindowOpacity(0)
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(400)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.anim.start()

    # ================= WAVEFORM =================

    def update_wave(self):
        bars = ""
        for i in range(20):
            height = int((math.sin(self.wave_phase + i * 0.3) + 1) * 3)
            bars += "▇" * height + " "
        self.wave_label.setText(bars)
        self.wave_phase += 0.3

    # ================= RECORD =================

    def toggle_recording(self):
        if not self.is_recording:
            self.recorder.start()
            self.record_button.setText("Stop Recording")
            self.record_button.setStyleSheet(self.stop_style())
            self.wave_timer.start(100)
            self.is_recording = True
        else:
            self.wave_timer.stop()
            self.wave_label.clear()

            self.record_button.setText("Processing...")
            self.record_button.setEnabled(False)

            audio_file = self.recorder.stop()
            self.is_recording = False

            threading.Thread(
                target=self.process_meeting,
                args=(audio_file,),
                daemon=True
            ).start()

    def process_meeting(self, audio_file):
        try:
            text, _ = self.transcriber.transcribe(audio_file)
            self.llm.store_transcript(text)
            mom_text, _ = self.llm.generate_mom(text)

            self.chat_display.append(
                "<div style='background:#eef2ff; padding:10px; border-radius:12px;'>"
                "<b>System:</b> MOM Generated Successfully</div><br>"
            )
            self.chat_display.append(mom_text)

        except Exception as e:
            self.chat_display.append(f"<b>Error:</b> {e}")

        self.process_finished.emit()

    # ================= CHAT =================

    def handle_chat(self):
        user_query = self.chat_input.text()
        if not user_query:
            return

        self.chat_display.append(
            f"<div style='background:#d6f5ff; padding:10px; border-radius:12px;'>"
            f"<b>You:</b> {user_query}</div><br>"
        )
        self.chat_input.clear()

        threading.Thread(
            target=self.generate_chat_response,
            args=(user_query,),
            daemon=True
        ).start()

    def generate_chat_response(self, user_query):
        answer = self.llm.chat(user_query)
        self.chat_display.append(
            f"<div style='background:#f1f3f9; padding:10px; border-radius:12px;'>"
            f"<b>Assistant:</b> {answer}</div><br>"
        )

    def reset_button(self):
        self.record_button.setText("Start Recording")
        self.record_button.setStyleSheet(self.start_style())
        self.record_button.setEnabled(True)

    # ================= SYSTEM TRAY =================

    def init_tray(self):
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setBrush(QBrush(QColor("#5f9cff")))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 64, 64)
        painter.end()

        icon = QIcon(pixmap)

        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("Meeting Intelligence Assistant")

        menu = QMenu()

        show_action = QAction("Open", self)
        quit_action = QAction("Quit", self)

        show_action.triggered.connect(self.show)
        quit_action.triggered.connect(QApplication.quit)

        menu.addAction(show_action)
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.show()

    def hide_to_tray(self):
        self.hide()

    # ================= DRAG =================

    def mousePressEvent(self, event):
        self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        delta = QPoint(event.globalPosition().toPoint() - self.oldPos)
        self.move(self.x() + delta.x(), self.y() + delta.y())
        self.oldPos = event.globalPosition().toPoint()


def run_app():
    app = QApplication(sys.argv)
    window = FloatingAssistant()
    window.show()
    sys.exit(app.exec())