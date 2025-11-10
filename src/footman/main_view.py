import logging
from qtpy import QtWidgets, QtCore, QtGui

from footman.gallery import GalleryView, GalleryController
from footman.movie_player import MovieView, MovieController

logger = logging.getLogger(__name__)

class MainView(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gallery_view = GalleryView()
        self.movie_view = MovieView()

        splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal)
        splitter.addWidget(self.gallery_view)
        splitter.addWidget(self.movie_view)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(splitter)

    def getGalleryView(self) -> GalleryView:
        return self.gallery_view

    def getMovieView(self) -> MovieView:
        return self.movie_view


class MainController(QtCore.QObject):
    def __init__(self, view: MainView = None, parent=None):
        super().__init__(parent)
        self.view = view or MainView()
        self.main_window = QtWidgets.QMainWindow()
        self.main_window.setCentralWidget(self.view)

        self.gallery_controller = GalleryController(self.view.getGalleryView())
        self.movie_controller = MovieController(self.view.getMovieView())
        self.gallery_controller.movieClicked.connect(self.onMovieClicked)

    def stop(self):
        logger.info("Stopping MainController...")
        self.gallery_controller.stop()

    def onMovieClicked(self, movie_path: str) -> None:
        self.movie_controller.setMoviePath(movie_path)

    def addMovie(self, thumbnail_path: str, movie_path: str) -> None:
        self.gallery_controller.addMovie(thumbnail_path, movie_path)

    def exec(self):
        self.main_window.show()


if __name__ == "__main__":
    import os
    import sys
    import glob

    from footman import util

    logging.basicConfig(level=logging.INFO)


    movie_paths = glob.glob("/home/user/Downloads/random_shite/*.mp4")
    thumbnails_dir = "/home/user/Downloads/random_shite/thumbnails/"
    pairs = []
    if not os.path.exists(thumbnails_dir):
        os.makedirs(thumbnails_dir)

    for movie_path in movie_paths:
        base_name = os.path.basename(movie_path)
        thumbnail_path = os.path.join(thumbnails_dir, f"{base_name}.jpg")
        if not os.path.exists(thumbnail_path):
            util.generate_video_thumbnail(movie_path, thumbnail_path)
        
        pairs.append((movie_path, thumbnail_path))

    app = QtWidgets.QApplication(sys.argv)
    main_controller = MainController()

    for movie_path, thumbnail_path in pairs:
        main_controller.addMovie(thumbnail_path, movie_path)

    main_controller.main_window.show()
    app.aboutToQuit.connect(main_controller.stop)
    app.exec()