from PySide6.QtWidgets import QWidget, QGridLayout, QSizePolicy
from ui.video_tile import VideoTile


class VideoGrid(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)   # مهم
        self.grid.setSpacing(2)

        self.grid_size = 2
        self.single_view = False

        # Create a maximum of 16 tiles once, reuse
        self.tiles = [VideoTile() for _ in range(16)]
        for t in self.tiles:
            # make sure tiles can expand
            t.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            t.double_clicked.connect(lambda tile=t: self.toggle_single(tile))

        self.update_grid()

    # -----------------------------------------------------

    def _clear_layout_only(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().setParent(None)

    def _apply_equal_stretch(self, rows: int, cols: int):
        # reset stretches (0..15) to avoid leftovers from previous modes
        for i in range(16):
            self.grid.setRowStretch(i, 0)
            self.grid.setColumnStretch(i, 0)

        for r in range(rows):
            self.grid.setRowStretch(r, 1)

        for c in range(cols):
            self.grid.setColumnStretch(c, 1)

    # -----------------------------------------------------

    def update_grid(self):
        """Rebuild layout without destroying tiles or players."""
        self._clear_layout_only()

        # Ensure equal stretch so tiles fill available area
        self._apply_equal_stretch(self.grid_size, self.grid_size)

        # Add tiles based on grid size
        index = 0
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                if index < len(self.tiles):
                    self.grid.addWidget(self.tiles[index], row, col)
                index += 1

    # -----------------------------------------------------

    def set_grid(self, size):
        self.grid_size = size
        self.single_view = False
        self.update_grid()

    # -----------------------------------------------------

    def toggle_single(self, tile):
        if self.single_view:
            self.single_view = False
            self.update_grid()
            return

        # Single view
        self.single_view = True
        self._clear_layout_only()

        # Make the single cell take all space
        self._apply_equal_stretch(1, 1)
        self.grid.addWidget(tile, 0, 0)

    # -----------------------------------------------------

    def get_tile(self, index):
        if 0 <= index < len(self.tiles):
            return self.tiles[index]
        return None
