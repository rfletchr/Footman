import os
import logging
from qtpy import QtCore
from footman.gallery.view import GalleryView
from footman.gallery.model import GalleryModel, GalleryItem
from footman.gallery.provider import ThumbnailProvider

logger = logging.getLogger(__name__)

class GalleryController(QtCore.QObject):
    movieClicked = QtCore.Signal(str)

    def __init__(self, view: GalleryView = None, parent=None):
        super().__init__(parent)
        self.thumbnail_provider = ThumbnailProvider()
        self.model = GalleryModel(self.thumbnail_provider)

        self.view = view or GalleryView()
        self.view.setModel(self.model)
        self.view.itemClicked.connect(self.onItemClicked)

    def stop(self):
        self.thumbnail_provider.stop()
        logger.info("GalleryController stopped.")

    def clear(self) -> None:
        self.model.clear()
       
    def addMovie(self, thumbnail_path: str, movie_path: str) -> None:
        item = GalleryItem(
            label=os.path.basename(movie_path),
            thumbnail_url=QtCore.QUrl.fromLocalFile(thumbnail_path),
            source_url=QtCore.QUrl.fromLocalFile(movie_path),
            unique_key=movie_path
        )
        self.model.addItem(item)
       

    def onItemClicked(self, index: QtCore.QModelIndex) -> None:
        item = self.model.itemFromIndex(index)
        movie_path = item.source_url.toLocalFile()
        self.movieClicked.emit(movie_path)
