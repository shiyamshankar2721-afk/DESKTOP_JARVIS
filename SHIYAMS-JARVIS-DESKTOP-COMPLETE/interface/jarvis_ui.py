import math, time, threading
from PySide6.QtCore import Qt, QTimer, QPointF, Signal, QObject
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QRadialGradient
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QTextEdit
from core.assistant import JarvisBrain
from core.voice_engine import VoiceEngine
from vision.hand_mouse import HandMouse

class Bridge(QObject):
    status = Signal(str)
    reply = Signal(str)

class Reactor(QWidget):
    def __init__(self):
        super().__init__()
        self.phase = 0.0
        self.setMinimumSize(390, 390)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(30)

    def tick(self):
        self.phase += 0.035
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width()/2, self.height()/2
        p.fillRect(self.rect(), QColor("#030914"))
        grad = QRadialGradient(QPointF(cx, cy), min(self.width(),self.height())*.46)
        grad.setColorAt(0, QColor(0, 120, 190, 65))
        grad.setColorAt(1, QColor(0, 0, 0, 0))
        p.fillRect(self.rect(), grad)
        p.translate(cx, cy)
        for i, radius in enumerate((65, 91, 122, 151, 170)):
            pen = QPen(QColor(35, 195, 255, 190-i*23), 2 if i < 2 else 1)
            pen.setDashPattern([8, 5] if i % 2 else [2, 4])
            p.setPen(pen)
            p.save()
            p.rotate(self.phase * (35 if i % 2 == 0 else -24))
            p.drawEllipse(QPointF(0,0), radius, radius)
            p.drawArc(int(-radius), int(-radius), int(radius*2), int(radius*2), 20*16, 105*16)
            p.restore()
        p.setPen(QPen(QColor("#65e5ff"), 3))
        p.drawEllipse(QPointF(0,0), 45, 45)
        p.setPen(QColor("#d0faff"))
        p.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        p.drawText(-48, 6, 96, 24, Qt.AlignmentFlag.AlignCenter, "J.A.R.V.I.S")
        p.setPen(QPen(QColor(45, 210, 255, 190), 2))
        for j in range(48):
            a = j*math.tau/48 + self.phase*.35
            r1, r2 = 178, 186 if j % 4 == 0 else 181
            p.drawLine(QPointF(math.cos(a)*r1, math.sin(a)*r1),
                       QPointF(math.cos(a)*r2, math.sin(a)*r2))

class JarvisWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.bridge = Bridge()
        self.bridge.status.connect(self.set_status)
        self.bridge.reply.connect(self.show_reply)
        self.brain = JarvisBrain()
        self.setWindowTitle("SHIYAM'S JARVIS — Desktop Edition")
        self.resize(1050, 800)
        self.setStyleSheet("""
            QWidget{background:#030914;color:#b9efff;font-family:'Segoe UI';}
            QLabel#status{color:#58dcff;}
            QPushButton{background:#08243a;border:1px solid #168ab5;border-radius:10px;padding:12px 18px;color:#d5f8ff;}
            QPushButton:hover{background:#104263;}
            QTextEdit{background:#061522;border:1px solid #12506c;border-radius:8px;color:#c6f6ff;padding:8px;}
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(28,20,28,22)
        top = QHBoxLayout()
        brand = QLabel("SHIYAM'S JARVIS")
        brand.setStyleSheet("font-size:22px;font-weight:700;color:#8cecff;")
        top.addWidget(brand); top.addStretch()
        self.clock = QLabel(); top.addWidget(self.clock)
        root.addLayout(top); root.addStretch()
        self.reactor = Reactor()
        root.addWidget(self.reactor, alignment=Qt.AlignmentFlag.AlignCenter)
        self.status = QLabel('READY — PRESS START LISTENING OR SAY "JARVIS"')
        self.status.setObjectName("status")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setStyleSheet("font-size:14px;font-weight:600;")
        root.addWidget(self.status)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumHeight(105)
        self.output.setPlaceholderText("JARVIS responses will appear here...")
        root.addWidget(self.output)
        self.detail = QLabel("VOICE  •  AI  •  VISION")
        self.detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail.setStyleSheet("color:#477f99;font-size:11px;letter-spacing:4px;")
        root.addWidget(self.detail)
        root.addStretch()
        row = QHBoxLayout()
        self.listen_btn = QPushButton("START LISTENING")
        self.listen_btn.clicked.connect(self.toggle_listening)
        self.hand_btn = QPushButton("START HAND MOUSE")
        self.hand_btn.clicked.connect(self.start_hand_mouse)
        row.addStretch(); row.addWidget(self.listen_btn); row.addWidget(self.hand_btn); row.addStretch()
        root.addLayout(row)
        self.voice = VoiceEngine(lambda s: self.bridge.status.emit(s), self.handle_command)
        self.listening = False
        self.timer = QTimer(self); self.timer.timeout.connect(self.update_clock); self.timer.start(1000)
        self.update_clock()

    def update_clock(self):
        self.clock.setText(time.strftime("%d %b %Y   •   %I:%M:%S %p"))

    def set_status(self, text):
        self.status.setText(text[:100])

    def show_reply(self, text):
        self.output.append("JARVIS: " + text)
        self.voice.speak(text)
        self.set_status("JARVIS RESPONDING")

    def toggle_listening(self):
        if not self.listening:
            self.voice.start()
            self.listening = True
            self.listen_btn.setText("STOP LISTENING")
        else:
            self.voice.stop()
            self.listening = False
            self.listen_btn.setText("START LISTENING")

    def handle_command(self, command):
        def work():
            self.bridge.status.emit("PROCESSING: " + command[:55].upper())
            result = self.brain.execute(command)
            self.bridge.reply.emit(result)
            self.bridge.status.emit('LISTENING — SAY "JARVIS"')
        threading.Thread(target=work, daemon=True).start()

    def start_hand_mouse(self):
        self.hand_btn.setEnabled(False)
        self.set_status("HAND MOUSE STARTING — PRESS Q IN CAMERA WINDOW TO STOP")
        def run():
            try:
                HandMouse().run()
                self.bridge.status.emit("HAND MOUSE STOPPED")
            except Exception as exc:
                self.bridge.status.emit("HAND MOUSE ERROR: " + str(exc))
            finally:
                self.hand_btn.setEnabled(True)
        threading.Thread(target=run, daemon=True).start()

    def closeEvent(self, event):
        self.voice.stop()
        event.accept()
