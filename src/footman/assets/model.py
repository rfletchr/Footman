import os
import shotgun_api3
from qtpy import QtGui, QtWidgets, QtCore, QtNetwork


class AssetLibraryModel(QtCore.QAbstractListModel):
    IdRole = QtCore.Qt.ItemDataRole.UserRole + 1
    LabelRole = QtCore.Qt.ItemDataRole.UserRole + 2
    PathRole = QtCore.Qt.ItemDataRole.UserRole + 3
    ProxyRole = QtCore.Qt.ItemDataRole.UserRole + 4

    working = QtCore.Signal(bool)
    requestThumbnail = QtCore.Signal(int, str)

    def __init__(
        self,
        base_filters: list,
        sg_connection: shotgun_api3.Shotgun,
        network_manager: QtNetwork.QNetworkAccessManager,
        parent: QtCore.QObject = None,
    ):
        super().__init__(parent)
        self.sg = sg_connection
        self.network_manager = network_manager
        self.base_filters = base_filters

        self._versions = []
        self._thumbnails = []
        self._id_to_index = {}

        self._page_count = 0
        self._page = 0
        self._limit = 100

        self._filters = []
        self._fetch_next_timer = QtCore.QTimer(self)
        self._generation = 0

    def buildFilters(
        self,
        query: str = None,
        tag_ids: list[int] = None,
    ) -> list:
        filters = self.base_filters.copy()

        if query:
            filters.append(
                [
                    "code",
                    "contains",
                    query,
                ]
            )

        if tag_ids:
            filters.append(
                ["tags", "in", [{"type": "Tag", "id": tag_id} for tag_id in tag_ids]]
            )

        return filters

    def setQuery(
        self, query: str = None, tag_ids: list[int] = None, page_size: int = None
    ):  
        self._generation += 1

        self._filters = self.buildFilters(query, tag_ids)

        summary = self.sg.summarize(
            entity_type="Version",
            filters=self._filters,
            summary_fields=[{"field": "id", "type": "count"}],
        )
        self._page_count = summary["summaries"]["id"]
        self._page = 0
        self._limit = page_size or 100

        self.beginResetModel()
        self._versions.clear()
        self._thumbnails.clear()
        self.endResetModel()
        self.fetch()


    def fetchNextPage(self):
        if self._page + 1 < self._page_count:
            self._page += 1
            self.fetch()

    def fetch(self):
        self.working.emit(True)
        entities = self.sg.find(
            "Version",
            filters=self._filters,
            fields=["code", "sg_path_to_frames", "sg_path_to_movie", "image"],
            limit=self._limit,
            page=self._page,
        )

      
        start_index = len(self._versions) - 1
        
        self.beginInsertRows(
            QtCore.QModelIndex(), start_index + 1, start_index + len(entities) 
        )

        for entity in entities:
            index = len(self._versions)
            self._versions.append(entity)
            self._thumbnails.append(None)
            self._id_to_index[entity["id"]] = index

            image_url = entity["image"]
            if not image_url:
                continue

            request = QtNetwork.QNetworkRequest(QtCore.QUrl(image_url))
            reply = self.network_manager.get(request)
            reply.setProperty("index", index)
            reply.setProperty("generation", self._generation)
            reply.finished.connect(self.onThumbnailReady)


        self.endInsertRows()
        self.working.emit(False)

    def onThumbnailReady(self):
        reply: QtNetwork.QNetworkReply = self.sender()
        if reply.error() != QtNetwork.QNetworkReply.NetworkError.NoError:
            reply.deleteLater()
            return

        index = reply.property("index")
        generation = reply.property("generation")

        if generation != self._generation:
            reply.deleteLater()
            return

        image_data = reply.readAll()

        pixmap = QtGui.QPixmap()
        pixmap.loadFromData(image_data)
        self._thumbnails[index] = pixmap

        self.dataChanged.emit(
            self.index(index),
            self.index(index),
            [QtCore.Qt.ItemDataRole.DecorationRole],
        )
        reply.deleteLater()

    def rowCount(self, parent: QtCore.QModelIndex = QtCore.QModelIndex()) -> int:
        return len(self._versions)

    def data(
        self, index: QtCore.QModelIndex, role: int = QtCore.Qt.ItemDataRole.DisplayRole
    ):
        if not index.isValid():
            return None

        version = self._versions[index.row()]
 
        if role == QtCore.Qt.ItemDataRole.DisplayRole:
            return version["code"]

        elif role == QtCore.Qt.ItemDataRole.DecorationRole:
            return self._thumbnails[index.row()]

        elif role == self.IdRole:
            return version["id"]

        elif role == self.LabelRole:
            return version["code"]

        elif role == self.PathRole:
            return version["sg_path_to_frames"]

        elif role == self.ProxyRole:
            return version["sg_path_to_movie"]
        return None
    
    def mimeTypes(self):
        return ["text/uri-list"]
    
    def mimeData(self, indexes):
        mime_data = QtCore.QMimeData()
        urls = []
        for index in indexes:
            if index.isValid():
                path = self.data(index, self.PathRole)
                if path:
                    urls.append(QtCore.QUrl.fromLocalFile(path))
        mime_data.setUrls(urls)
        return mime_data
    
    def flags(self, index):
        return super().flags(index) | QtCore.Qt.ItemFlag.ItemIsDragEnabled


class ThumbnailProvider(QtCore.QObject):
    imageReady = QtCore.Signal(int, QtGui.QImage)

    def __init__(
        self,
        cache_path: str,
        network_manager: QtNetwork.QNetworkAccessManager,
        parent: QtCore.QObject = None,
    ):
        super().__init__(parent)
        self.network_manager = network_manager
        self.cache_path = cache_path
        
    def requestThumbnail(self, entity_id:int, url:str ) -> None:
        cache_path = os.path.join(self.cache_path, f"{entity_id}_thumbnail.png")

        if os.path.exists(cache_path):
            image = QtGui.QImage(cache_path)
            self.imageReady.emit(entity_id, image)
            return
        request = QtNetwork.QNetworkRequest(QtCore.QUrl(url))
        reply = self.network_manager.get(request)
        reply.setProperty("entity_id", entity_id)
        reply.setProperty("cache_path", cache_path)
        reply.finished.connect(self.onThumbnailDownloaded)

    def onThumbnailDownloaded(self):
        reply: QtNetwork.QNetworkReply = self.sender()
        if reply.error() != QtNetwork.QNetworkReply.NetworkError.NoError:
            reply.deleteLater()
            return

        entity_id = reply.property("entity_id")
        cache_path = reply.property("cache_path")

        image_data = reply.readAll()

        image = QtGui.QImage()
        image.loadFromData(image_data)
        image.save(cache_path)

        self.imageReady.emit(entity_id, image)
        reply.deleteLater()




if __name__ == "__main__":
    import os

    app = QtWidgets.QApplication([])
    sg = shotgun_api3.Shotgun(
        os.environ["SITE_NAME"],
        script_name=os.environ["SCRIPT_NAME"],
        api_key=os.environ["API_KEY"],
    )

    project = sg.find_one("Project", [["name", "is", "Library"]])

    network_manager = QtNetwork.QNetworkAccessManager()
    model = AssetLibraryModel([["project", "is", project]], sg, network_manager)
    model.setQuery()

    view = QtWidgets.QListView()
    view.setModel(model)
    view.show()
    app.exec()
