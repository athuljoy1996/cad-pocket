"""CAD Pocket: offline-first parametric CAD editor for Android (Kivy)."""
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

from cadpocket_core import Model

BG = (0.055, 0.075, 0.12, 1)
PANEL = (0.09, 0.12, 0.18, 1)
ACCENT = (0.2, 0.65, 0.95, 1)


class CadPocket(App):
    def build(self):
        self.title = "CAD Pocket"
        self.model = Model()
        self.operation = "union"
        self.root_ui = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        self.root_ui.background_color = BG
        self.root_ui.add_widget(Label(text="[b]CAD POCKET[/b]  ·  Offline parametric CAD",
                                     markup=True, size_hint_y=None, height=dp(38),
                                     color=(0.88, 0.93, 1, 1)))
        self.root_ui.add_widget(Label(text="Feature tree · Boolean CSG · Undo/redo · Project files · OpenSCAD",
                                     size_hint_y=None, height=dp(24), color=(0.55, 0.68, 0.84, 1)))
        self.root_ui.add_widget(self._toolbar())
        self.root_ui.add_widget(self._editor())
        self.tree = BoxLayout(orientation="vertical", spacing=dp(5), size_hint_y=None)
        self.tree.bind(minimum_height=self.tree.setter("height"))
        self.root_ui.add_widget(Label(text="MODEL FEATURES", size_hint_y=None, height=dp(24),
                                     color=(0.55, 0.72, 0.95, 1)))
        from kivy.uix.scrollview import ScrollView
        scroll = ScrollView(size_hint_y=0.34)
        scroll.add_widget(self.tree)
        self.root_ui.add_widget(scroll)
        self.root_ui.add_widget(Label(text="SCAD preview", size_hint_y=None, height=dp(22),
                                     color=(0.55, 0.72, 0.95, 1)))
        self.scad = TextInput(readonly=True, font_name="RobotoMono", font_size=dp(11),
                              background_color=PANEL, foreground_color=(0.77, 0.88, 1, 1),
                              size_hint_y=0.28)
        self.root_ui.add_widget(self.scad)
        self.refresh()
        return self.root_ui

    def button(self, text, callback, color=PANEL, height=42):
        b = Button(text=text, size_hint_y=None, height=dp(height),
                   background_normal="", background_color=color, color=(0.9, 0.94, 1, 1))
        b.bind(on_release=lambda *_: callback())
        return b

    def _toolbar(self):
        bar = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(5))
        for text, cb in [("Undo", lambda: self.action(self.model.undo)),
                         ("Redo", lambda: self.action(self.model.redo)),
                         ("Save", self.save_project), ("Open", self.open_project),
                         ("Export SCAD", self.export_scad)]:
            bar.add_widget(self.button(text, cb, ACCENT if text == "Export SCAD" else PANEL))
        return bar

    def _editor(self):
        box = BoxLayout(orientation="vertical", spacing=dp(6), size_hint_y=None, height=dp(164))
        row = BoxLayout(spacing=dp(5), size_hint_y=None, height=dp(40))
        self.kind = Spinner(text="box", values=("box", "cylinder", "gear"),
                            background_normal="", background_color=PANEL)
        self.op = Spinner(text="union", values=("union", "difference", "intersection"),
                          background_normal="", background_color=PANEL)
        self.op.bind(text=lambda _, value: setattr(self, "operation", value))
        row.add_widget(self.kind); row.add_widget(self.op)
        box.add_widget(row)
        self.dimensions = TextInput(text="width=30, depth=20, height=10",
                                    multiline=False, hint_text="Shape dimensions in mm",
                                    size_hint_y=None, height=dp(42))
        box.add_widget(self.dimensions)
        actions = BoxLayout(spacing=dp(5), size_hint_y=None, height=dp(42))
        actions.add_widget(self.button("Add feature", self.add_feature, ACCENT))
        actions.add_widget(self.button("Move selected", self.move_selected))
        actions.add_widget(self.button("Delete selected", self.delete_selected))
        box.add_widget(actions)
        box.add_widget(Label(text="Box: width=30, depth=20, height=10   ·   Cylinder: radius=8, height=20",
                             size_hint_y=None, height=dp(24), font_size=dp(11),
                             color=(0.55, 0.68, 0.84, 1)))
        return box

    def parse_dimensions(self):
        values = {}
        for item in self.dimensions.text.split(","):
            key, value = item.strip().split("=", 1)
            values[key.strip()] = float(value.strip())
        return values

    def add_feature(self):
        try:
            self.model.add(self.kind.text, self.parse_dimensions(), self.operation)
            self.refresh()
        except Exception as exc:
            self.message("Could not add feature", str(exc))

    def selected_index(self):
        return getattr(self, "_selected", None)

    def move_selected(self):
        index = self.selected_index()
        if index is None:
            return self.message("Select a feature", "Choose a feature in the model tree first.")
        self.model.move(index, dx=10)
        self.refresh()

    def delete_selected(self):
        index = self.selected_index()
        if index is not None:
            self.model.remove(index)
            self._selected = None
            self.refresh()

    def action(self, callback):
        if callback():
            self._selected = None
            self.refresh()

    def refresh(self):
        self.tree.clear_widgets()
        for index, part in enumerate(self.model.parts):
            mark = "●" if part.enabled else "○"
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(4))
            label = self.button(f"{mark}  {index + 1}. {part.name}  ·  {part.operation}",
                                lambda i=index: setattr(self, "_selected", i),
                                ACCENT if self.selected_index() == index else PANEL, 38)
            row.add_widget(label)
            row.add_widget(self.button("Toggle", lambda i=index: self.toggle(i), PANEL, 38))
            self.tree.add_widget(row)
        self.scad.text = self.model.to_scad()

    def toggle(self, index):
        self.model.toggle(index)
        self.refresh()

    def save_project(self):
        try:
            path = Path(self.user_data_dir) / "cadpocket_project.cadpocket"
            self.model.save(path)
            self.message("Project saved", f"Saved on this device:\n{path}")
        except Exception as exc:
            self.message("Save failed", str(exc))

    def open_project(self):
        path = Path(self.user_data_dir) / "cadpocket_project.cadpocket"
        if not path.exists():
            return self.message("No saved project", "Save a project on this device first.")
        try:
            self.model = Model.load(path)
            self._selected = None
            self.refresh()
        except Exception as exc:
            self.message("Open failed", str(exc))

    def export_scad(self):
        try:
            path = Path(self.user_data_dir) / (self.model.name.replace(" ", "_") + ".scad")
            path.write_text(self.model.to_scad(), encoding="utf-8")
            self.message("SCAD exported", f"OpenSCAD source saved on this device:\n{path}")
        except Exception as exc:
            self.message("Export failed", str(exc))

    def message(self, title, detail):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        content.add_widget(Label(text=detail))
        popup = Popup(title=title, content=content, size_hint=(0.88, 0.42))
        content.add_widget(self.button("Close", popup.dismiss, ACCENT))
        popup.open()


if __name__ == "__main__":
    CadPocket().run()
