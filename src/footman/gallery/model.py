import typing
from qtpy import QtCore
from footman.gallery.provider import ThumbnailProvider

class GalleryItem(typing.NamedTuple):
    label: str
    thumbnail_url: QtCore.QUrl
    source_url: QtCore.QUrl
    unique_key: str


class GalleryModel(QtCore.QAbstractListModel):
    def __init__(self, provider: ThumbnailProvider, parent=None):
        super().__init__(parent)
        self._items: typing.List[GalleryItem] = []
        self._key_to_index: typing.Dict[str, int] = {}
        
        self._provider = provider
        self._provider.thumbnailReady.connect(self.onThumbnailReady)

    def rowCount(self, parent: QtCore.QModelIndex = QtCore.QModelIndex()) -> int:
        return len(self._items)
    
    def clear(self) -> None:
        self.beginResetModel()
        self._items.clear()
        self._key_to_index.clear()
        self.endResetModel()

    def addItem(self, item: GalleryItem) -> None:
        self.beginInsertRows(QtCore.QModelIndex(), len(self._items), len(self._items))
        self._items.append(item)
        self._key_to_index[item.unique_key] = len(self._items) - 1
        self.endInsertRows()

    def itemFromIndex(self, index: QtCore.QModelIndex) -> typing.Optional[GalleryItem]:
        if not index.isValid() or index.row() >= len(self._items):
            return None
        return self._items[index.row()]

    def onThumbnailReady(self, unique_key: str) -> None:
        index = self._key_to_index.get(unique_key)
        if index is not None:
            self.dataChanged.emit(self.index(index), self.index(index))

    def data(self, index: QtCore.QModelIndex, role: int = QtCore.Qt.ItemDataRole.DisplayRole) -> typing.Any:
        if not index.isValid() or index.row() >= len(self._items):
            return None
        
        item = self._items[index.row()]
        
        if role == QtCore.Qt.ItemDataRole.DecorationRole:
            return self._provider.getThumbnail(item)
          
        elif role == QtCore.Qt.ItemDataRole.DisplayRole:
            return item.label
        
        return None
    
    # add mimeTypes, items can be dragged from the gallery using the source_url
    def mimeTypes(self) -> typing.List[str]:
        return ["text/uri-list"]
    
    def mimeData(self, indexes: typing.List[QtCore.QModelIndex]) -> QtCore.QMimeData:
        mime_data = QtCore.QMimeData()
        urls = []
        for index in indexes:
            item = self.itemFromIndex(index)
            if item:
                urls.append(item.source_url)
        mime_data.setUrls(urls)
        return mime_data
    
    def flags(self, index: QtCore.QModelIndex) -> QtCore.Qt.ItemFlags:
        default_flags = super().flags(index)
        if index.isValid():
            return default_flags | QtCore.Qt.ItemFlag.ItemIsDragEnabled
        return default_flags
    
    def supportedDragActions(self):
        return QtCore.Qt.DropAction.CopyAction