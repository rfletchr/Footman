import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork
from footman.assets.model import AssetLibraryModel
from footman.assets.view import AssetLibraryView


class AssetController(QtCore.QObject):
    queryStringChanged = QtCore.Signal(str)
    nextPageRequested = QtCore.Signal()
    def __init__(
        self,
        base_filters: list,
        shotgun: shotgun_api3.Shotgun,
        network_manager: QtNetwork.QNetworkAccessManager,
        view: AssetLibraryView = None,
        parent: QtCore.QObject = None,
        
    ):
        super().__init__(parent)
        self.shotgun = shotgun
        self.network_manager = network_manager
        self.model = AssetLibraryModel(base_filters, shotgun, network_manager, parent=parent)
        self.view = view or AssetLibraryView(parent=parent)
        self.view.setModel(self.model)
        self.view.queryStringChanged.connect(self.queryStringChanged)
        
        self.model.working.connect(self.setBusy)
        self.view.nextPageRequested.connect(self.model.fetchNextPage)

    def setBusy(self, busy: bool) -> None:
        cursor = QtCore.Qt.CursorShape.WaitCursor if busy else QtCore.Qt.CursorShape.ArrowCursor
        QtWidgets.QApplication.setOverrideCursor(cursor) if busy else QtWidgets.QApplication.restoreOverrideCursor()

if __name__ == "__main__":
    import os
    app = QtWidgets.QApplication([])
    sg = shotgun_api3.Shotgun(
        os.environ["SITE_NAME"],
        script_name=os.environ["SCRIPT_NAME"],
        api_key=os.environ["API_KEY"],
    )

    project = sg.find_one("Project", [["name", "is", "Library"]])
    base_filters = [["project", "is", project]]

    network_manager = QtNetwork.QNetworkAccessManager()
    controller = AssetController(base_filters, sg, network_manager)
    controller.model.setQuery()
    controller.view.show()
    
    app.exec()