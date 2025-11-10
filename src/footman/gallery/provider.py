from __future__ import annotations
import typing
import threading
import collections
import urllib.request
import logging

from qtpy import QtCore, QtGui, QtWidgets

if typing.TYPE_CHECKING:
    from footman.gallery.model import GalleryItem

logger = logging.getLogger(__name__)

StandardPixmap = QtWidgets.QStyle.StandardPixmap

class ThumbnailProvider(QtCore.QObject):
    thumbnailReady = QtCore.Signal(str)

    def __init__(self, cache_size=200, queue_size=200, thread_count=4, max_icon_size:QtCore.QSize=None, parent=None):
        super().__init__(parent)
        self._cache = BoundedDictionary[str, QtGui.QPixmap](max_size=cache_size)
        self._dequeue = collections.deque["GalleryItem"](maxlen=queue_size)
        self._queue_lock = threading.Lock()
        self._interrupt_event = threading.Event()

        self._workers = list[threading.Thread]()
        for _ in range(thread_count):
            worker = threading.Thread(target=self._processQueue)
            self._workers.append(worker)
            worker.start()

        self._icon_size = max_icon_size or QtCore.QSize(1024, 1024/16*9)

        style = QtWidgets.QApplication.style()
        self._loading_pixmap = style.standardIcon(StandardPixmap.SP_BrowserReload).pixmap(self._icon_size)
        self._error_pixmap = style.standardIcon(StandardPixmap.SP_MessageBoxCritical).pixmap(self._icon_size)

    def stop(self):
        logger.info("Stopping ThumbnailProvider...")
        
        self._interrupt_event.set()
        for worker in self._workers:
            logger.debug(f"Waiting for worker thread to finish...: {worker.name}")
            worker.join()

        logger.info("ThumbnailProvider stopped.")

    def getThumbnail(self, item: "GalleryItem") -> QtGui.QPixmap:
        if item.unique_key in self._cache:
            return self._cache[item.unique_key]
        
        self._cache[item.unique_key] = self._loading_pixmap

        with self._queue_lock:
            self._dequeue.append(item)        

        return self._loading_pixmap
    
    def _processQueue(self):
        logger.debug(f"Worker thread started...: {threading.current_thread().name}")
        while not self._interrupt_event.is_set():
            self._interrupt_event.wait(0.1)
            

            with self._queue_lock:
                if not self._dequeue:
                    continue

                item: "GalleryItem" = self._dequeue.popleft()
            
            
            if item.thumbnail_url.isLocalFile():
                self._processLocalItem(item)
            else:
                self._processRemoteItem(item)

        logger.debug(f"Worker thread exiting...: {threading.current_thread().name}")


    def _processLocalItem(self, item: "GalleryItem") -> None:
        try:
            with open(item.thumbnail_url.toLocalFile(), "rb") as f:
                data = f.read()

        except Exception:
            logger.exception(f"Failed to load local thumbnail: {item.thumbnail_url}")
            self._sendErrorToMainThread(item.unique_key)
            return
        
        image = QtGui.QImage.fromData(data)
        
        if image.isNull():
            self._sendErrorToMainThread(item.unique_key)
        else:
            self._buildPixmapInMainThread(item.unique_key, image)

    def _processRemoteItem(self, item: "GalleryItem") -> None:
        try:
            with urllib.request.urlopen(item.thumbnail_url.toString()) as response:
                data = response.read()
        
        except Exception:
            self._sendErrorToMainThread(item.unique_key)
            return
        
        image = QtGui.QImage.fromData(data)
        if image.isNull():
            self._sendErrorToMainThread(item.unique_key)
        else:
            self._buildPixmapInMainThread(item.unique_key, image)

    def _buildPixmapInMainThread(self, unique_key: str, image: QtGui.QImage) -> None:
        QtCore.QMetaObject.invokeMethod(
            self,
            "_onImageReady",
            QtCore.Qt.ConnectionType.QueuedConnection,
            QtCore.Q_ARG(str, unique_key),
            QtCore.Q_ARG(QtGui.QImage, image)
        )

    def _sendErrorToMainThread(self, unique_key: str) -> None:
        QtCore.QMetaObject.invokeMethod(
            self,
            "_onImageError",
            QtCore.Qt.ConnectionType.QueuedConnection,
            QtCore.Q_ARG(str, unique_key)
        )
    @QtCore.Slot(str, QtGui.QImage)
    def _onImageReady(self, unique_key: str, image: QtGui.QImage) -> None:
        pixmap = QtGui.QPixmap(self._icon_size)
        pixmap.fill(QtCore.Qt.GlobalColor.black)
        painter = QtGui.QPainter(pixmap)

        scaled_image = image.scaled(
            self._icon_size,
            QtCore.Qt.AspectRatioMode.KeepAspectRatio,
            QtCore.Qt.TransformationMode.SmoothTransformation
        )
        x = (self._icon_size.width() - scaled_image.width()) // 2
        y = (self._icon_size.height() - scaled_image.height()) // 2
        painter.drawImage(x, y, scaled_image)
       
        painter.end()

        self._cache[unique_key] = pixmap
        self.thumbnailReady.emit(unique_key)

    @QtCore.Slot(str)
    def _onImageError(self, unique_key: str) -> None:
        self._cache[unique_key] = self._error_pixmap
        self.thumbnailReady.emit(unique_key)


class BoundedDictionary(typing.Generic[typing.TypeVar('K'), typing.TypeVar('V')]):
    """
    A simple bounded dictionary that evicts the oldest item when the maximum size is exceeded.
    This works well with a gallery that is being scrolled through, keeping recently used items in memory.
    """
    def __init__(self, max_size: int):
        self._max_size = max_size
        self._data = {}
        self._order = []

    def __setitem__(self, key, value):
        if key not in self._data and len(self._data) >= self._max_size:
            oldest_key = self._order.pop(0)
            del self._data[oldest_key]
        self._data[key] = value
        if key not in self._order:
            self._order.append(key)

    def __getitem__(self, key):
        return self._data[key]

    def __contains__(self, key):
        return key in self._data