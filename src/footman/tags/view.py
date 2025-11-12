from qtpy import QtWidgets, QtCore

class TagListView(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.setPlaceholderText("Search...")

        self.filter_proxy_model = QtCore.QSortFilterProxyModel()

        self.list_view = QtWidgets.QListView()
        self.list_view.setModel(self.filter_proxy_model)
        
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.addWidget(self.search_bar)
        main_layout.addWidget(self.list_view)

        self.search_bar.textChanged.connect(self.onSearchTextChanged)

    def onSearchTextChanged(self, text: str) -> None:
        self.filter_proxy_model.setFilterFixedString(text)

    def setModel(self, model: QtCore.QAbstractListModel) -> None:
        self.filter_proxy_model.setSourceModel(model)

        


