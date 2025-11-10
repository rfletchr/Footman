from qtpy import QtWidgets, QtCore, QtGui, QtMultimedia, QtMultimediaWidgets
from superqt import QRangeSlider
StandardPixmap = QtWidgets.QStyle.StandardPixmap
PlaybackState = QtMultimedia.QMediaPlayer.PlaybackState
# make the handle a triangle
slider_style = """
    QSlider::groove:horizontal {
        height: 5px;
        background: #C8C8C8;
    }
    QSlider::handle:horizontal {
        width: 5px;
        background: #6496FA;
        margin: -10px 0;
    }
"""

placeholder_style = """
    QLabel {
        background-color: #000000;
        color: #FFFFFF;
        font-size: 24px;
    }
"""

class PlaybackControlsView(QtWidgets.QWidget):
    playClicked = QtCore.Signal()
    pauseClicked = QtCore.Signal()
    positionChanged = QtCore.Signal(int)
    rangeChanged = QtCore.Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.play_button = QtWidgets.QPushButton()
        self.play_button.setIcon(self.style().standardIcon(StandardPixmap.SP_MediaPlay))
        self.pause_button = QtWidgets.QPushButton()
        self.pause_button.setIcon(self.style().standardIcon(StandardPixmap.SP_MediaPause))
        self.pause_button.setVisible(False)

        self.playhead_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.playhead_slider.setStyleSheet(slider_style)
        
        # enable and show ticks
        self.playhead_slider.setTickPosition(QtWidgets.QSlider.TickPosition.TicksBelow)
        self.playhead_slider.setTickInterval(1000)

        self.playback_range_slider = QRangeSlider(QtCore.Qt.Orientation.Horizontal)

        sliders_layout = QtWidgets.QVBoxLayout()
        sliders_layout.addWidget(self.playhead_slider)
        sliders_layout.addWidget(self.playback_range_slider)

        layout = QtWidgets.QHBoxLayout(self)
        layout.addWidget(self.play_button)
        layout.addWidget(self.pause_button)
        layout.addLayout(sliders_layout)

        self.play_button.clicked.connect(self.playClicked)
        self.pause_button.clicked.connect(self.pauseClicked)
        self.playback_range_slider.valueChanged.connect(self.rangeChanged)
        self.playhead_slider.valueChanged.connect(self.positionChanged)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed
        )

    def setPlaybackState(self, state: PlaybackState) -> None:
        self.__playback_state = state
        if state == PlaybackState.PlayingState:
            self.play_button.setVisible(False)
            self.pause_button.setVisible(True)
        else:
            self.play_button.setVisible(True)
            self.pause_button.setVisible(False)

    def setDuration(self, duration_ms: int) -> None:
        self.blockSignals(True)
        self.playhead_slider.setMaximum(duration_ms)
        self.playback_range_slider.setMaximum(duration_ms)
        self.playback_range_slider.setValue((0, duration_ms))
        self.blockSignals(False)

    def setPosition(self, position_ms: int) -> None:
        self.blockSignals(True)
        self.playhead_slider.setValue(position_ms)
        self.blockSignals(False)

        
class MovieView(QtWidgets.QWidget):
    playClicked = QtCore.Signal()
    pauseClicked = QtCore.Signal()
    rangeChanged = QtCore.Signal(tuple)
    positionChanged = QtCore.Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.__playback_state = PlaybackState.StoppedState
        self.video_widget = QtMultimediaWidgets.QVideoWidget()
        self.video_widget.setMinimumSize(400, 300)

        self.controls_view = PlaybackControlsView()
        self.controls_view.playClicked.connect(self.playClicked)
        self.controls_view.pauseClicked.connect(self.pauseClicked)
        self.controls_view.rangeChanged.connect(self.rangeChanged)
        self.controls_view.positionChanged.connect(self.positionChanged)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.video_widget)
        layout.addWidget(self.controls_view)

    def getVideoWidget(self) -> QtMultimediaWidgets.QVideoWidget:
        return self.video_widget
    

    def setPlaybackState(self, state: PlaybackState) -> None:
        self.__playback_state = state
        
        self.controls_view.setPlaybackState(state)

    def setPosition(self, position_ms: int) -> None:
        self.controls_view.setPosition(position_ms)

    def setDuration(self, duration_ms: int) -> None:
        self.controls_view.setDuration(duration_ms)

    def setRange(self, start_ms: int, end_ms: int) -> None:
        self.controls_view.playback_range_slider.setValue((start_ms, end_ms))


    

class MovieController(QtCore.QObject):
    def __init__(self, view: MovieView = None, parent=None):
        super().__init__(parent)
        self.view = view or MovieView()
        self.view.playClicked.connect(self.play)
        self.view.pauseClicked.connect(self.pause)
        self.view.rangeChanged.connect(self.onRangeChanged)
        self.view.positionChanged.connect(self.setPosition)
        
        self.media_player = QtMultimedia.QMediaPlayer()
        self.media_player.setVideoOutput(self.view.getVideoWidget())
        self.media_player.playbackStateChanged.connect(self.view.setPlaybackState)
        self.media_player.positionChanged.connect(self.onPositionChanged)
        self.media_player.durationChanged.connect(self.onDurationChanged)
        self.media_player.setLoops(QtMultimedia.QMediaPlayer.Loops.Infinite)

        self.__duration = (0,0)

    def onDurationChanged(self, duration_ms: int) -> None:
        self.__duration = (0, duration_ms)
        self.view.setDuration(duration_ms)
        # get the frame rate to set tick interval

    

    
    def onPositionChanged(self, position_ms: int) -> None:
        if position_ms < self.__duration[0] or position_ms > self.__duration[1]:
            self.media_player.setPosition(self.__duration[0])
            return
        self.view.setPosition(position_ms)

    def onRangeChanged(self, range_tuple: tuple) -> None:
        self.__duration = range_tuple

    def setMoviePath(self, movie_path: str) -> None:
        url = QtCore.QUrl.fromLocalFile(movie_path)
        self.media_player.setSource(url)
        self.play()

    def play(self) -> None:
        self.media_player.play()

    def pause(self) -> None:
        self.media_player.pause()

    def stop(self) -> None:
        self.media_player.stop()

    def setPosition(self, position_ms: int) -> None:
        self.media_player.setPosition(position_ms)


       
if __name__ == "__main__":
    import sys

    app = QtWidgets.QApplication(sys.argv)
    movie_controller = MovieController()
    movie_controller.setMoviePath("/home/user/Downloads/random_shite/137287_mobile_gif.mp4")
    movie_controller.play()
    movie_controller.view.show()


    sys.exit(app.exec())