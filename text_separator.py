#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys
from pathlib import Path
from typing import List

from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QProgressBar,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QCheckBox,
)


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\wÁÉÍÓÚáéíóúÑñÜü'-]+\b", text, flags=re.UNICODE))


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    return text.strip()


def is_timestamp_line(line: str) -> bool:
    s = line.strip()
    return bool(re.fullmatch(r"\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}", s))


def is_index_line(line: str) -> bool:
    return bool(re.fullmatch(r"\d+", line.strip()))


def starts_dialogue(line: str) -> bool:
    s = line.strip()
    return s.startswith(">>") or s.startswith(">") or s.startswith("- ")


def strong_sentence_end(text: str) -> bool:
    s = text.strip()
    return s.endswith((".", "!", "?", "…", '."','!"','?"',".”","!”","?”"))


def should_join_subtitle_line(current: str, next_line: str) -> bool:
    """
    Decide si una línea de subtítulo debe unirse a la siguiente.
    Heurística pensada para subtítulos ASR/JDownloader.
    """
    cur = current.strip()
    nxt = next_line.strip()

    if not cur:
        return False

    if not nxt:
        return False

    # Nunca mezclar cambios claros de diálogo
    if starts_dialogue(nxt) and not starts_dialogue(cur):
        return False

    # Si la línea actual es una marca como [Music], mejor separarla
    if re.fullmatch(r"\[[^\]]+\]", cur, flags=re.IGNORECASE):
        return False

    # Si la siguiente línea es una marca como [Music], también separar
    if re.fullmatch(r"\[[^\]]+\]", nxt, flags=re.IGNORECASE):
        return False

    # Caso normal de subtítulo: si no terminó fuerte, unir
    if not strong_sentence_end(cur):
        return True

    # Si terminó en puntuación fuerte, pero la siguiente empieza en minúscula
    # o parece continuación natural, también unir
    if re.match(r"^[a-záéíóúñ]", nxt):
        return True

    # Si la línea actual es muy corta, suele ser continuación visual
    if len(cur) <= 25 and not starts_dialogue(nxt):
        return True

    return False


def clean_srt_to_plain_lines(text: str) -> str:
    """
    Limpia un SRT y devuelve un texto base mucho más útil:
    1) quita números y timestamps
    2) conserva solo contenido textual
    3) une líneas consecutivas de subtítulo en frases/bloques coherentes
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    subtitle_lines: List[str] = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if is_index_line(stripped):
            continue

        if is_timestamp_line(stripped):
            continue

        subtitle_lines.append(stripped)

    if not subtitle_lines:
        return ""

    merged: List[str] = []
    current = subtitle_lines[0]

    for line in subtitle_lines[1:]:
        if should_join_subtitle_line(current, line):
            current = f"{current} {line}".strip()
        else:
            merged.append(current.strip())
            current = line

    if current.strip():
        merged.append(current.strip())

    # Compactar solo un poco, sin destruir la estructura
    result = "\n".join(merged)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def looks_like_heading(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if starts_dialogue(s):
        return False
    if len(s) > 90:
        return False
    if s.endswith(":"):
        return True
    if re.fullmatch(r"[A-ZÁÉÍÓÚÑ0-9 ,;:\-()/'\"&]+", s) and len(s.split()) <= 12:
        return True
    return False


def is_probably_continuation(prev_line: str, line: str) -> bool:
    prev = prev_line.strip()
    cur = line.strip()
    if not prev or not cur:
        return False

    if starts_dialogue(cur) and not starts_dialogue(prev):
        return False

    if prev.endswith((",", ";", ":", "—", "-", "(", "[", "/")):
        return True

    if re.match(r"^[a-záéíóúñ]", cur):
        return True

    if len(prev) < 70 and len(cur) < 70 and not strong_sentence_end(prev):
        return True

    return False


def rebuild_paragraphs_from_lines(text: str) -> List[str]:
    """
    Reconstruye párrafos a partir del texto limpio.
    Respeta mejor bloques de entrevista y marcas especiales.
    """
    lines = [ln.strip() for ln in text.split("\n")]
    paragraphs: List[str] = []
    current = ""

    for line in lines:
        if not line:
            if current.strip():
                paragraphs.append(current.strip())
                current = ""
            continue

        # Bloques especiales como [Music]
        if re.fullmatch(r"\[[^\]]+\]", line, flags=re.IGNORECASE):
            if current.strip():
                paragraphs.append(current.strip())
                current = ""
            paragraphs.append(line)
            continue

        # Diálogos: mantenerlos como su propio bloque, pero permitiendo continuidad
        if starts_dialogue(line):
            if current.strip() and not starts_dialogue(current):
                paragraphs.append(current.strip())
                current = line
                continue

        if looks_like_heading(line):
            if current.strip():
                paragraphs.append(current.strip())
                current = ""
            paragraphs.append(line)
            continue

        if not current:
            current = line
            continue

        if is_probably_continuation(current, line):
            current = f"{current} {line}".strip()
        else:
            if strong_sentence_end(current):
                paragraphs.append(current.strip())
                current = line
            else:
                current = f"{current} {line}".strip()

    if current.strip():
        paragraphs.append(current.strip())

    cleaned = []
    for p in paragraphs:
        p = re.sub(r"\s+", " ", p).strip()
        if p:
            cleaned.append(p)
    return cleaned


def split_into_paragraphs(text: str) -> List[str]:
    text = normalize_text(text)

    raw_paragraphs = re.split(r"\n\s*\n+", text)
    collapsed = []
    for p in raw_paragraphs:
        p = re.sub(r"\s*\n\s*", " ", p).strip()
        if p:
            collapsed.append(p)

    # Si aún parecen ser solo líneas sueltas, reconstruir mejor
    if len(collapsed) <= 2 or all(count_words(p) < 35 for p in collapsed[:8]):
        rebuilt = rebuild_paragraphs_from_lines(text)
        if rebuilt:
            return rebuilt

    return collapsed


def split_into_sentences(text: str) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    pattern = r'.+?(?:[.!?…](?:["”\'])?|$)'
    parts = re.findall(pattern, text)
    parts = [p.strip() for p in parts if p.strip()]
    return parts if parts else [text]


def split_sentence_by_clauses(sentence: str) -> List[str]:
    sentence = re.sub(r"\s+", " ", sentence).strip()
    if not sentence:
        return []

    parts = re.split(r'(?<=[,;:])\s+', sentence)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) > 1:
        return parts

    connectors = (
        r'and|but|because|so|which|that|however|therefore|although|while|then|'
        r'moreover|meanwhile|instead|otherwise|also|plus'
    )
    parts = re.split(rf'\s+(?=(?:{connectors})\b)', sentence, flags=re.IGNORECASE)
    parts = [p.strip() for p in parts if p.strip()]
    return parts if parts else [sentence]


def split_by_words(text: str, max_words: int) -> List[str]:
    words = text.split()
    if not words:
        return []

    chunks = []
    current = []
    for word in words:
        trial = current + [word]
        if len(trial) <= max_words:
            current = trial
        else:
            if current:
                chunks.append(" ".join(current).strip())
            current = [word]
    if current:
        chunks.append(" ".join(current).strip())
    return chunks


def split_large_paragraph(paragraph: str, max_words: int) -> List[str]:
    paragraph = paragraph.strip()
    if count_words(paragraph) <= max_words:
        return [paragraph]

    sentences = split_into_sentences(paragraph)

    if len(sentences) == 1 and count_words(sentences[0]) > max_words:
        clauses = split_sentence_by_clauses(sentences[0])

        if len(clauses) == 1 and count_words(clauses[0]) > max_words:
            return split_by_words(clauses[0], max_words)

        chunks = []
        current = ""
        for clause in clauses:
            candidate = f"{current} {clause}".strip() if current else clause
            if count_words(candidate) <= max_words:
                current = candidate
            else:
                if current:
                    chunks.append(current.strip())
                if count_words(clause) <= max_words:
                    current = clause
                else:
                    chunks.extend(split_by_words(clause, max_words))
                    current = ""
        if current:
            chunks.append(current.strip())
        return chunks

    chunks = []
    current = ""
    for sentence in sentences:
        if count_words(sentence) > max_words:
            if current:
                chunks.append(current.strip())
                current = ""
            chunks.extend(split_large_paragraph(sentence, max_words))
            continue

        candidate = f"{current} {sentence}".strip() if current else sentence
        if count_words(candidate) <= max_words:
            current = candidate
        else:
            if current:
                chunks.append(current.strip())
            current = sentence

    if current:
        chunks.append(current.strip())

    return chunks


def split_text_semantically(text: str, max_words: int) -> List[str]:
    paragraphs = split_into_paragraphs(text)
    prepared_paragraphs = []

    for p in paragraphs:
        if count_words(p) <= max_words:
            prepared_paragraphs.append(p)
        else:
            prepared_paragraphs.extend(split_large_paragraph(p, max_words))

    chunks = []
    current = ""

    for paragraph in prepared_paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if count_words(candidate) <= max_words:
            current = candidate
        else:
            if current:
                chunks.append(current.strip())
            current = paragraph

    if current:
        chunks.append(current.strip())

    return chunks


def join_text_files_from_folder(folder: Path, prefix: str) -> Path:
    files = sorted(folder.glob(f"{prefix}_*.txt"))
    files = [
        f for f in files
        if not f.name.endswith("_indice.txt")
        and "_unido" not in f.stem
        and "_limpio" not in f.stem
    ]

    if not files:
        raise ValueError("No se encontraron archivos para unir con ese prefijo.")

    parts = []
    for file in files:
        content = file.read_text(encoding="utf-8", errors="replace").strip()
        if content:
            parts.append(content)

    if not parts:
        raise ValueError("Los archivos encontrados están vacíos.")

    output_path = folder / f"{prefix}_unido.txt"
    output_path.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    return output_path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Separador inteligente de texto para traducción v5")
        self.resize(1000, 800)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        intro = QLabel(
            "v5: mejora el tratamiento de subtítulos SRT de YouTube/JDownloader.\n"
            "Primero limpia el archivo y une líneas consecutivas del subtítulo en bloques coherentes.\n"
            "Luego reconstruye párrafos, respeta mejor los diálogos con >> y finalmente divide el texto en partes."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        files_box = QGroupBox("Archivos")
        files_layout = QGridLayout(files_box)

        self.input_edit = QLineEdit()
        self.output_edit = QLineEdit()

        btn_input = QPushButton("Examinar...")
        btn_output = QPushButton("Elegir carpeta...")

        btn_input.clicked.connect(self.select_input_file)
        btn_output.clicked.connect(self.select_output_folder)

        files_layout.addWidget(QLabel("Archivo de entrada:"), 0, 0)
        files_layout.addWidget(self.input_edit, 0, 1)
        files_layout.addWidget(btn_input, 0, 2)

        files_layout.addWidget(QLabel("Carpeta de salida:"), 1, 0)
        files_layout.addWidget(self.output_edit, 1, 1)
        files_layout.addWidget(btn_output, 1, 2)

        layout.addWidget(files_box)

        options_box = QGroupBox("Opciones")
        options_layout = QFormLayout(options_box)

        self.max_words_spin = QSpinBox()
        self.max_words_spin.setRange(50, 10000)
        self.max_words_spin.setValue(1800)
        self.max_words_spin.setSingleStep(50)

        self.prefix_edit = QLineEdit("parte")
        self.remove_srt_check = QCheckBox("Limpiar primero el archivo SRT (recomendado)")
        self.remove_srt_check.setChecked(True)

        options_layout.addRow("Máximo de palabras por archivo:", self.max_words_spin)
        options_layout.addRow("Prefijo para los archivos:", self.prefix_edit)
        options_layout.addRow("", self.remove_srt_check)

        layout.addWidget(options_box)

        buttons_layout = QHBoxLayout()
        self.preview_btn = QPushButton("Vista previa")
        self.process_btn = QPushButton("Procesar y guardar")
        self.save_clean_btn = QPushButton("Guardar texto limpio")
        self.join_btn = QPushButton("Unir partes")
        self.clear_btn = QPushButton("Limpiar")

        self.preview_btn.clicked.connect(self.preview_split)
        self.process_btn.clicked.connect(self.process_and_save)
        self.save_clean_btn.clicked.connect(self.save_clean_text)
        self.join_btn.clicked.connect(self.join_parts)
        self.clear_btn.clicked.connect(self.clear_all)

        buttons_layout.addWidget(self.preview_btn)
        buttons_layout.addWidget(self.process_btn)
        buttons_layout.addWidget(self.save_clean_btn)
        buttons_layout.addWidget(self.join_btn)
        buttons_layout.addWidget(self.clear_btn)

        layout.addLayout(buttons_layout)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.output_console = QPlainTextEdit()
        self.output_console.setReadOnly(True)
        layout.addWidget(self.output_console)

    def log(self, text: str):
        self.output_console.appendPlainText(text)

    def select_input_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo de texto",
            "",
            "Archivos de texto (*.txt *.srt *.md *.log);;Todos los archivos (*.*)"
        )
        if path:
            self.input_edit.setText(path)

    def select_output_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de salida")
        if path:
            self.output_edit.setText(path)

    def clear_all(self):
        self.input_edit.clear()
        self.output_edit.clear()
        self.prefix_edit.setText("parte")
        self.max_words_spin.setValue(1800)
        self.remove_srt_check.setChecked(True)
        self.output_console.clear()
        self.progress.setValue(0)

    def load_raw_text(self) -> str:
        input_path = self.input_edit.text().strip()
        if not input_path:
            raise ValueError("Debes elegir un archivo de entrada.")
        if not Path(input_path).exists():
            raise ValueError("El archivo de entrada no existe.")
        return Path(input_path).read_text(encoding="utf-8", errors="replace")

    def load_clean_text(self) -> str:
        text = self.load_raw_text()

        if self.remove_srt_check.isChecked():
            text = clean_srt_to_plain_lines(text)

        text = normalize_text(text)

        if not text.strip():
            raise ValueError("El archivo quedó vacío después de limpiarlo.")
        return text

    def build_chunks(self) -> List[str]:
        clean_text = self.load_clean_text()
        max_words = self.max_words_spin.value()
        chunks = split_text_semantically(clean_text, max_words)
        if not chunks:
            raise ValueError("No se pudieron generar partes.")
        return chunks

    def save_clean_text(self):
        self.output_console.clear()
        self.progress.setValue(10)

        try:
            clean_text = self.load_clean_text()
            output_dir = self.output_edit.text().strip()
            if not output_dir:
                raise ValueError("Debes elegir una carpeta de salida.")

            out_path = Path(output_dir)
            out_path.mkdir(parents=True, exist_ok=True)

            prefix = self.prefix_edit.text().strip() or "parte"
            clean_file = out_path / f"{prefix}_limpio.txt"
            clean_file.write_text(clean_text + "\n", encoding="utf-8")

            self.progress.setValue(100)
            self.log("Texto limpio generado correctamente.")
            self.log(f"Archivo: {clean_file.name}")
            self.log("")
            self.log("Primeras líneas del texto limpio:")
            preview_lines = "\n".join(clean_text.splitlines()[:12])
            self.log(preview_lines)

            QMessageBox.information(
                self,
                "Texto limpio guardado",
                f"Se creó el archivo:\n{clean_file}"
            )

        except Exception as e:
            self.progress.setValue(0)
            QMessageBox.critical(self, "Error", str(e))

    def preview_split(self):
        self.output_console.clear()
        self.progress.setValue(5)

        try:
            clean_text = self.load_clean_text()
            paragraphs = split_into_paragraphs(clean_text)
            chunks = split_text_semantically(clean_text, self.max_words_spin.value())
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.progress.setValue(0)
            return

        self.progress.setValue(100)
        self.log("Primero se limpió el SRT y luego se procesó ese resultado.")
        self.log(f"Líneas del texto limpio: {len(clean_text.splitlines())}")
        self.log(f"Párrafos detectados/reconstruidos: {len(paragraphs)}")
        self.log(f"Se generarían {len(chunks)} archivos.\n")

        self.log("Ejemplo del texto limpio (primeras líneas):")
        self.log("\n".join(clean_text.splitlines()[:10]))
        self.log("-" * 72)

        for i, chunk in enumerate(chunks, start=1):
            words = count_words(chunk)
            preview = chunk[:280].replace("\n", " ")
            if len(chunk) > 280:
                preview += "..."
            self.log(f"Archivo {i:03d} | {words} palabras")
            self.log(preview)
            self.log("-" * 72)

    def process_and_save(self):
        self.output_console.clear()
        self.progress.setValue(5)

        try:
            clean_text = self.load_clean_text()
            chunks = split_text_semantically(clean_text, self.max_words_spin.value())

            output_dir = self.output_edit.text().strip()
            if not output_dir:
                raise ValueError("Debes elegir una carpeta de salida.")

            out_path = Path(output_dir)
            out_path.mkdir(parents=True, exist_ok=True)

            prefix = self.prefix_edit.text().strip() or "parte"
            total = len(chunks)

            clean_file = out_path / f"{prefix}_limpio.txt"
            clean_file.write_text(clean_text + "\n", encoding="utf-8")
            self.log(f"Guardado: {clean_file.name} (texto limpio sin numeración ni tiempos)")

            for i, chunk in enumerate(chunks, start=1):
                filename = f"{prefix}_{i:03d}.txt"
                file_path = out_path / filename
                file_path.write_text(chunk.strip() + "\n", encoding="utf-8")

                progress_value = int((i / total) * 100)
                self.progress.setValue(progress_value)
                self.log(f"Guardado: {file_path.name} ({count_words(chunk)} palabras)")

            index_path = out_path / f"{prefix}_indice.txt"
            lines = [
                "ÍNDICE DE ARCHIVOS GENERADOS",
                "",
                f"Texto limpio base: {clean_file.name}",
                ""
            ]
            for i, chunk in enumerate(chunks, start=1):
                filename = f"{prefix}_{i:03d}.txt"
                lines.append(f"{filename} -> {count_words(chunk)} palabras")
            index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

            self.log("")
            self.log(f"Proceso terminado. Se guardaron {len(chunks)} archivos de partes.")
            self.log(f"También se creó: {index_path.name}")

            QMessageBox.information(
                self,
                "Listo",
                f"Se guardaron {len(chunks)} archivos de partes en:\n{out_path}\n\n"
                f"Además se guardó el texto limpio base."
            )

        except Exception as e:
            self.progress.setValue(0)
            QMessageBox.critical(self, "Error", str(e))

    def join_parts(self):
        self.output_console.clear()
        self.progress.setValue(10)

        try:
            output_dir = self.output_edit.text().strip()
            if not output_dir:
                raise ValueError("Debes elegir la carpeta donde están las partes.")

            out_path = Path(output_dir)
            if not out_path.exists():
                raise ValueError("La carpeta de salida no existe.")

            prefix = self.prefix_edit.text().strip() or "parte"
            joined_file = join_text_files_from_folder(out_path, prefix)

            self.progress.setValue(100)
            self.log(f"Archivo unido creado: {joined_file.name}")

            QMessageBox.information(
                self,
                "Unión completada",
                f"Se creó el archivo:\n{joined_file}"
            )

        except Exception as e:
            self.progress.setValue(0)
            QMessageBox.critical(self, "Error", str(e))


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
