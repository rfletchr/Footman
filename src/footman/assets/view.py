from qtpy import QtCore, QtGui, QtWidgets
from footman.assets.delegate import ThumbnailDelegate

class IconView(QtWidgets.QListView):
    selectionChanged = QtCore.Signal(list)
    nextPageRequested = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.setFlow(QtWidgets.QListView.Flow.LeftToRight)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setDragDropMode(QtWidgets.QAbstractItemView.DragDropMode.DragOnly)
        self.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)
        self.verticalScrollBar().valueChanged.connect(self.onSliderMoved)

        # reduce the scrollbar sensitivity
        self.verticalScrollBar().setSingleStep(40)

    def onSliderMoved(self, position):
        is_at_bottom = position == self.verticalScrollBar().maximum()
        if is_at_bottom:
            self.nextPageRequested.emit()

    def onSelectionChanged(self, selected, deselected):
        indexes = self.selectedIndexes()
        self.selectionChanged.emit(indexes)

    def setModel(self, model):
        original_model = self.model()
        
        super().setModel(model)

        if original_model is None:
            self.selectionModel().selectionChanged.connect(self.onSelectionChanged)
    
    def startDrag(self, supportedActions):
        drag = QtGui.QDrag(self)
        drag.setMimeData(self.model().mimeData(self.selectedIndexes()))

        if self.selectedIndexes():
            index = self.selectedIndexes()[0]
            pixmap = self.model().data(index, QtCore.Qt.ItemDataRole.DecorationRole)
            if isinstance(pixmap, QtGui.QPixmap):
                drag.setPixmap(pixmap.scaled(128, 128, QtCore.Qt.AspectRatioMode.KeepAspectRatio))
        
        drag.exec_(QtCore.Qt.DropAction.CopyAction)

class AssetLibraryView(QtWidgets.QWidget):
    nextPageRequested = QtCore.Signal()
    queryStringChanged = QtCore.Signal(str)
    

    def __init__(self, parent=None):
        super().__init__(parent)
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.setPlaceholderText("Search...")

        self.columns_count_spinbox = QtWidgets.QSpinBox()
        self.columns_count_spinbox.setMinimum(1)
        self.columns_count_spinbox.setMaximum(10)
        self.columns_count_spinbox.setValue(4)

        self.icon_view_delegate = ThumbnailDelegate()

        self.icon_view = IconView()
        self.icon_view.setItemDelegate(self.icon_view_delegate)

   
        upper_layout = QtWidgets.QHBoxLayout()
        upper_layout.addWidget(self.search_bar)
        upper_layout.addWidget(QtWidgets.QLabel("Columns:"))
        upper_layout.addWidget(self.columns_count_spinbox)

        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.addLayout(upper_layout)
        main_layout.addWidget(self.icon_view)

        self.columns_count_spinbox.valueChanged.connect(self.calculateGridSize)
        self.icon_view.nextPageRequested.connect(self.nextPageRequested)
        self.search_bar.editingFinished.connect(self.onEditingFinished)

        self.setMinimumWidth(640)

    def onEditingFinished(self) -> None:
        query = self.search_bar.text()
        self.queryStringChanged.emit(query)

    def calculateGridSize(self) -> None:
        columns = self.columns_count_spinbox.value()
        margins = self.icon_view.viewport().contentsMargins()

        # margins + fudge factor
        lost_width = margins.left() + margins.right() + 1

        available_width = self.icon_view.viewport().width() - lost_width

        grid_width = max(1, available_width // columns)
        grid_height = grid_width

        self.icon_view_delegate.setCellSize(QtCore.QSize(grid_width, grid_height))
        self.icon_view.setGridSize(QtCore.QSize(grid_width, grid_height))

    def setModel(self, model: QtGui.QStandardItemModel) -> None:
        self.icon_view.setModel(model)

    def resizeEvent(self, event):
        self.calculateGridSize()
        return super().resizeEvent(event)
    
    def show(self) -> None:
        self.calculateGridSize()
        super().show()

    def resetScrollPosition(self) -> None:
        self.icon_view.verticalScrollBar().setValue(0)

    

    
