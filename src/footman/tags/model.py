import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork

class ShotgunTagModel(QtCore.QAbstractListModel):
    IdRole = QtCore.Qt.ItemDataRole.UserRole + 1
    NameRole = QtCore.Qt.ItemDataRole.UserRole + 2

    def __init__(
        self,
        sg_connection: shotgun_api3.Shotgun,
        parent: QtCore.QObject=None,
    ):
        super().__init__(parent)
        self.sg = sg_connection
        self._tags = []
        self._check_values = []
        self._tag_icon: QtGui.QIcon = None

    def checkedTagIds(self) -> list:
        return [
            tag["id"]
            for tag, checked in zip(self._tags, self._check_values)
            if checked
        ]

    def setQuery(self):
        self.beginResetModel()
        self._tags = self.sg.find(
            "Tag",
            [],
            ["id", "name"],
            order=[{"field_name": "name", "direction": "asc"}],
        )
        self._check_values = [False] * len(self._tags)
        self.endResetModel()

    def rowCount(self, parent:QtCore.QModelIndex=QtCore.QModelIndex()) -> int:
        return len(self._tags)
    
    def flags(self, index):
        return super().flags(index) | QtCore.Qt.ItemFlag.ItemIsUserCheckable
    
    def data(self, index: QtCore.QModelIndex, role: int=QtCore.Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() < 0 or index.row() >= len(self._tags):
            return None
        
        tag = self._tags[index.row()]

        if role == QtCore.Qt.ItemDataRole.DisplayRole or role == self.NameRole:
            return tag["name"]
        elif role == self.IdRole:
            return tag["id"]
        elif role == QtCore.Qt.ItemDataRole.CheckStateRole:
            return QtCore.Qt.CheckState.Checked if self._check_values[index.row()] else QtCore.Qt.CheckState.Unchecked
        elif role == QtCore.Qt.ItemDataRole.DecorationRole:
            return self._tag_icon
        
        return None
    
    def setTagIcon(self, icon: QtGui.QIcon) -> None:
        self.beginResetModel()
        self._tag_icon = icon
        self.endResetModel()
    
    def setData(self, index: QtCore.QModelIndex, value, role: int=QtCore.Qt.ItemDataRole.EditRole):
        if not index.isValid() or index.row() < 0 or index.row() >= len(self._tags):
            return False
        
        if role == QtCore.Qt.ItemDataRole.CheckStateRole:
            self._check_values[index.row()] = (value == QtCore.Qt.CheckState.Checked.value)
            self.dataChanged.emit(index, index, [role])
            return True
        
        return False