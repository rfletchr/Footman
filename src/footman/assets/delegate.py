import typing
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

        full_rect = typing.cast(QtCore.QRect, option.rect)

        
        palette = typing.cast(QtGui.QPalette, option.palette)

        padded_rect = full_rect.adjusted(4, 4, -4, -4)

        painter.save()
        painter.setBrush(palette.alternateBase())
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.drawRoundedRect(padded_rect, 8, 8)
        painter.restore()

        painter.save()
        if option.state & QtWidgets.QStyle.StateFlag.State_Selected:
            painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
            pen = QtGui.QPen(palette.highlight().color(), 4)
            painter.setPen(pen)
            painter.drawRoundedRect(padded_rect.adjusted(2, 2, -2, -2), 8, 8)

        painter.restore()

        padded_rect = padded_rect.adjusted(8, 8, -8, -8)

        # assign the pixmap 4/5 of the height
        pixmap_height = int(padded_rect.height() * 0.8)
        pixmap_rect = QtCore.QRect(
            padded_rect.left(),
            padded_rect.top(),
            padded_rect.width(),
            pixmap_height,
        )

        text_rect = QtCore.QRect(
            padded_rect.left(),
            padded_rect.top() + pixmap_height,
            padded_rect.width(),
            padded_rect.height() - pixmap_height,
        )

        if isinstance(pixmap, QtGui.QPixmap):
            scaled_pixmap = pixmap.scaled(
                pixmap_rect.size(),
                QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                QtCore.Qt.TransformationMode.SmoothTransformation,
            )
            scaled_rect = scaled_pixmap.rect()
            scaled_rect.moveCenter(pixmap_rect.center())
            painter.drawPixmap(scaled_rect, scaled_pixmap)
           
        else:
            painter.drawText(
                pixmap_rect,
                QtCore.Qt.AlignmentFlag.AlignCenter,
                "No Image",
            )

        painter.drawText(
            text_rect,
            QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.TextFlag.TextWordWrap,
            label,
        )
