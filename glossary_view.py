"""Prozor Recnik: pretraga i lista pojmova sa objasnjenjima."""

from PyQt6.QtWidgets import QDialog, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout

from screens import Tabela, natpis


class RecnikProzor(QDialog):
    """Ne blokira glavni prozor, pa moze da ostane otvoren uz pitanja."""

    def __init__(self, recnik, roditelj=None):
        super().__init__(roditelj)
        self.recnik = recnik
        self.setWindowTitle("Recnik pojmova")
        self.resize(640, 520)
        self.setMinimumSize(360, 300)

        self.pretraga = QLineEdit()
        self.pretraga.setPlaceholderText("Pretrazi pojmove, npr. kapo")
        self.pretraga.setClearButtonEnabled(True)
        self.pretraga.textChanged.connect(self.prikazi)
        self.tabela = Tabela(["Pojam", "Objasnjenje"], izbor=False)
        self.prazno = natpis("stavka", "Nema takvog pojma u recniku.", prelom=True)
        self.broj = natpis("podnozje")
        self.zatvori = QPushButton("Zatvori")
        self.zatvori.setAutoDefault(False)  # Enter u pretrazi ne zatvara prozor
        self.zatvori.clicked.connect(self.close)
        dno = QHBoxLayout()
        dno.addWidget(self.broj, 1)
        dno.addWidget(self.zatvori)

        kolona = QVBoxLayout(self)
        kolona.setContentsMargins(20, 20, 20, 20)
        kolona.setSpacing(12)
        kolona.addWidget(self.pretraga)
        kolona.addWidget(self.prazno)
        kolona.addWidget(self.tabela, 1)
        kolona.addStretch(0)
        kolona.addLayout(dno)
        self.prikazi("")

    def otvori(self):
        """Prikazuje prozor od pocetka, ili ga vraca napred ako je vec otvoren."""
        self.pretraga.clear()
        self.show()
        self.raise_()
        self.activateWindow()
        self.pretraga.setFocus()

    def prikazi(self, upit):
        pojmovi = self.recnik.trazi(upit)
        self.tabela.popuni([(red["pojam"], red["objasnjenje"]) for red in pojmovi])
        self.tabela.setVisible(bool(pojmovi))
        self.prazno.setVisible(not pojmovi)
        self.broj.setText(
            f"Prikazano pojmova: {len(pojmovi)} od {len(self.recnik.pojmovi)}")
