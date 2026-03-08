import os
from PyQt5.QtWidgets import QFileDialog, QMessageBox
from PyQt5.QtWebEngineWidgets import QWebEnginePage

class PDFHandler:
    """
    Handle “Save as PDF” for a QWebEngineView:
      - prompts for filename
      - invokes printToPdf
      - notifies user on success/failure
    """
    def __init__(self, parent):
        self.parent = parent

    def save_pdf(self, view):
        """
        Show a Save‐File dialog, then print the given web‐view to PDF.
        """
        dialog = QFileDialog(self.parent)
        dialog.setWindowTitle("Save Page as PDF")
        dialog.setAcceptMode(QFileDialog.AcceptSave)
        dialog.setNameFilter("PDF files (*.pdf)")
        dialog.setDefaultSuffix("pdf")

        if dialog.exec_() != QFileDialog.Accepted:
            return

        path = dialog.selectedFiles()[0]
        page: QWebEnginePage = view.page()
        # connect to the completion signal
        page.pdfPrintingFinished.connect(lambda p, ok: self._on_pdf_finished(p, ok))
        # request PDF write
        page.printToPdf(path)

    def _on_pdf_finished(self, file_path, success):
        """
        Called when PDF write completes.
        """
        if success:
            QMessageBox.information(self.parent, "PDF Saved", f"PDF successfully saved to:\n{file_path}")
        else:
            QMessageBox.warning(self.parent, "PDF Failed", "Failed to save PDF file.")
