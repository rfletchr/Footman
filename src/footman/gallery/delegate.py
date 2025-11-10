from qtpy import QtWidgets, QtCore, QtGui

class ThumbnailDelegate(QtWidgets.QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._cell_size = QtCore.QSize(128, 96)

    def setCellSize(self, size: QtCore.QSize) -> None:
        self._cell_size = size

    def sizeHint(self, option: QtWidgets.QStyleOptionViewItem, index: QtCore.QModelIndex) -> QtCore.QSize:
        return self._cell_size
    
    def paint(self, painter: QtGui.QPainter, option: QtWidgets.QStyleOptionViewItem, index: QtCore.QModelIndex) -> None:
        pixmap = index.data(QtCore.Qt.ItemDataRole.DecorationRole)
        label = index.data(QtCore.Qt.ItemDataRole.DisplayRole)

        # make a rect with a 2px margin
        margin_rect = option.rect.adjusted(2, 2, -2, -2)

        if option.state & QtWidgets.QStyle.StateFlag.State_Selected:
            fill = option.palette.highlight()
           
        else:
            fill = option.palette.alternateBase()

        painter.fillRect(margin_rect, fill)

        usable_rect = margin_rect.adjusted(5, 5, -5, -25)
        if isinstance(pixmap, QtGui.QPixmap):
            scaled_pixmap = pixmap.scaled(
                usable_rect.size(),
                QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                QtCore.Qt.TransformationMode.SmoothTransformation
            )
            pixmap_x = usable_rect.x() + (usable_rect.width() - scaled_pixmap.width()) // 2
            pixmap_y = usable_rect.y() + (usable_rect.height() - scaled_pixmap.height()) // 2
            painter.drawPixmap(pixmap_x, pixmap_y, scaled_pixmap)

        painter.drawText(usable_rect, QtCore.Qt.AlignmentFlag.AlignBottom | QtCore.Qt.AlignmentFlag.AlignHCenter, label)
