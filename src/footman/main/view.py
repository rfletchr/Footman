from qtpy import QtGui, QtWidgets, QtCore, QtNetwork

from footman.assets.view import AssetLibraryView
from footman.tags.view import TagListView
from footman.movie_player import MovieView


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, parent: QtCore.QObject = None):
        super().__init__(parent)
        self.setWindowTitle("Footman")
        self._asset_view = AssetLibraryView()

        self.setCentralWidget(self._asset_view)

        # Dock for Tag List
        self._tag_list_view = TagListView()
        tag_dock = QtWidgets.QDockWidget("Tags", self)
        tag_dock.setWidget(self._tag_list_view)
        self.addDockWidget(QtCore.Qt.DockWidgetArea.LeftDockWidgetArea, tag_dock)

        # Dock for Movie Player
        self._movie_view = MovieView()
        movie_dock = QtWidgets.QDockWidget("Movie Player", self)
        movie_dock.setWidget(self._movie_view)
        self.addDockWidget(QtCore.Qt.DockWidgetArea.RightDockWidgetArea, movie_dock)
    

    def assetView(self) -> AssetLibraryView:
        return self._asset_view
    
    def tagListView(self) -> TagListView:
        return self._tag_list_view
    
    def movieView(self) -> MovieView:
        return self._movie_view

    
        