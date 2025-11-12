import os
import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork
from footman.assets.model import AssetLibraryModel
from footman.assets.view import AssetLibraryView
from footman.assets.provider import ThumbnailProvider


class AssetController(QtCore.QObject):
    queryStringChanged = QtCore.Signal(str)
    nextPageRequested = QtCore.Signal()
    def __init__(
        self,
        base_filters: list,
        shotgun: shotgun_api3.Shotgun,
        network_manager: QtNetwork.QNetworkAccessManager,
        cache_path:str,
        view: AssetLibraryView = None,        
        parent: QtCore.QObject = None,
        
    ):
        super().__init__(parent)
        self.shotgun = shotgun
        self.thumbnail_provider = ThumbnailProvider(cache_path)
        
        self.thumbnail_thread = QtCore.QThread()
        self.thumbnail_provider.moveToThread(self.thumbnail_thread)
        self.thumbnail_thread.start()

        self.model = AssetLibraryModel(base_filters, shotgun, network_manager)
        
        self.view = view or AssetLibraryView()
        self.view.setModel(self.model)
        self.view.queryStringChanged.connect(self.queryStringChanged)

        self.model.working.connect(self.setBusy)
        self.model.requestThumbnail.connect(self.thumbnail_provider.requestThumbnail)
        self.thumbnail_provider.imageReady.connect(self.model.setThumbnail)
        self.view.nextPageRequested.connect(self.onNextPageRequested)

    def shutdown(self)-> None:
        self.thumbnail_thread.quit()
        self.thumbnail_thread.wait()

    def onNextPageRequested(self) -> None:
        self.model.fetchNextPage()

    def setBusy(self, busy: bool) -> None:
        cursor = QtCore.Qt.CursorShape.WaitCursor if busy else QtCore.Qt.CursorShape.ArrowCursor
        QtWidgets.QApplication.setOverrideCursor(cursor) if busy else QtWidgets.QApplication.restoreOverrideCursor()

    def resetViewScroll(self) -> None:
        self.view.resetScrollPosition()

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