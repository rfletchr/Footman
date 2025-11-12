import os
import urllib.request
from qtpy import QtCore, QtGui, QtNetwork

class ThumbnailProvider(QtCore.QObject):
    imageReady = QtCore.Signal(int, QtGui.QImage)

    def __init__(
        self,
        cache_path: str,
        parent: QtCore.QObject = None,
    ):
        super().__init__(parent)
        self.cache_path = cache_path
        
    def requestThumbnail(self, entity_id:int, url:str ) -> None:
        cache_path = os.path.join(self.cache_path, f"{entity_id}_thumbnail.png")

        if os.path.exists(cache_path):
            image = QtGui.QImage(cache_path)
            self.imageReady.emit(entity_id, image)
            return
        
        with urllib.request.urlopen(url) as response:
            data = response.read()
            image = QtGui.QImage()
            image.loadFromData(data)
            image.save(cache_path)
            self.imageReady.emit(entity_id, image)
        
        