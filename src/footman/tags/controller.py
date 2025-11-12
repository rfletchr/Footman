import qtawesome as qta
import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork

from footman.tags.model import ShotgunTagModel
from footman.tags.view import TagListView


class TagController(QtCore.QObject):
    checkedTagsChanged = QtCore.Signal(list)

    def __init__(
        self,
        sg_connection: shotgun_api3.Shotgun,
        view: TagListView = None,
        parent=None,
    ):
        super().__init__(parent)
        self.model = ShotgunTagModel(sg_connection)
        self.model.setTagIcon(qta.icon("fa6s.tag"))
        self.view = view or TagListView()

        self.view.setModel(self.model)

        self.view.search_bar.textChanged.connect(self.onSearchTextChanged)
        self.model.dataChanged.connect(self.onDataChanged)

    def onSearchTextChanged(self, text: str) -> None:
        self.view.filter_proxy_model.setFilterFixedString(text)

    def onDataChanged(self, topLeft: QtCore.QModelIndex, bottomRight: QtCore.QModelIndex, roles: list=[]) -> None:
        if QtCore.Qt.ItemDataRole.CheckStateRole in roles:
            checked_ids = self.model.checkedTagIds()
            self.checkedTagsChanged.emit(checked_ids)


if __name__ == "__main__":
    import os
    app = QtWidgets.QApplication([])
    sg = shotgun_api3.Shotgun(
        os.environ["SITE_NAME"],
        script_name=os.environ["SCRIPT_NAME"],
        api_key=os.environ["API_KEY"],
    )

    controller = TagController(sg)
    controller.model.setQuery()
    controller.view.show()
    app.exec()