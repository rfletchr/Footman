import os
import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork

from footman.main.view import MainWindow
from footman.assets.controller import AssetController
from footman.tags.controller import TagController
from footman.movie_player import MovieController


class MainController(QtCore.QObject):
    def __init__(
        self,
        base_filters: list,
        shotgun: shotgun_api3.Shotgun,
        network_manager: QtNetwork.QNetworkAccessManager,
        view: MainWindow = None,
        parent: QtCore.QObject = None,
    ):
        super().__init__(parent)
        self.shotgun = shotgun
        self.network_manager = network_manager
        self.view = view or MainWindow()
        self.tag_controller = TagController(
            shotgun,
            self.view.tagListView(),
            parent=self,
        )

        cache_root = QtCore.QStandardPaths.writableLocation(
            QtCore.QStandardPaths.StandardLocation.CacheLocation
        )
        cache_path = QtCore.QDir(cache_root).filePath("thumbnails")
        os.makedirs(cache_path, exist_ok=True)

        self.asset_controller = AssetController(
            base_filters,
            shotgun,
            network_manager,
            cache_path,
            view=self.view.assetView(),
            parent=self,
        )

        self.movie_controller = MovieController(self.view.movieView())

        self.__checked_tag_ids = []
        self.__query_string = ""

        self.tag_controller.checkedTagsChanged.connect(self.onCheckedTagsChanged)
        self.asset_controller.queryStringChanged.connect(self.onQueryStringChanged)

    def onCheckedTagsChanged(self, tag_ids: list) -> None:
        self.__checked_tag_ids = tag_ids
        self.updateAssets()

    def onQueryStringChanged(self, query: str) -> None:
        self.__query_string = query
        self.updateAssets()
        
    def updateAssets(self) -> None:
        self.asset_controller.model.setQuery(
            query=self.__query_string,
            tag_ids=self.__checked_tag_ids,
        )
        self.asset_controller.resetViewScroll()


    def show(self) -> None:
        self.view.show()

    def shutdown(self) -> None:
        self.asset_controller.shutdown()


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
    controller = MainController(base_filters, sg, network_manager)
    controller.asset_controller.model.setQuery()
    controller.tag_controller.model.setQuery()
    controller.show()

    app.exec()
    controller.shutdown()
