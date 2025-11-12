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

        self.asset_controller = AssetController(
            base_filters,
            shotgun,
            network_manager,
            view=self.view.assetView(),
            parent=self,
        )

        self.movie_controller = MovieController(self.view.movieView())

        self.__checked_tag_ids = []
        self.__query_string = ""
        self.__query_timer = QtCore.QTimer(self)
        self.__page = 0
        self.__max_pages = 0

        self.tag_controller.checkedTagsChanged.connect(self.onCheckedTagsChanged)
        self.asset_controller.queryStringChanged.connect(self.onQueryStringChanged)

    def onCheckedTagsChanged(self, tag_ids: list) -> None:
        self.__page = 0
        self.__checked_tag_ids = tag_ids
        self.__query_timer.singleShot(1000, self.updateAssets)

    def onQueryStringChanged(self, query: str) -> None:
        self.__page = 0
        self.__query_string = query
        self.__query_timer.singleShot(1000, self.updateAssets)

    def updateAssets(self) -> None:
        self.asset_controller.model.setQuery(
            query=self.__query_string,
            tag_ids=self.__checked_tag_ids,
        )

    def show(self) -> None:
        self.view.show()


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
