import os
import sys
import gi

# Parche de compatibilidade para Windows/MSYS2
if sys.platform == "win32":
    os.add_dll_directory(r"C:\msys64\mingw64\bin")

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
from conexionBD import ConexionBD


class AppClub(Gtk.Window):
    """Xanela principal para a xestión da plantilla de fútbol."""

    def __init__(self):
        super().__init__(title="Xestión Deportiva - Club de Fútbol")
        self.set_default_size(900, 600)
        self.db = ConexionBD()

        # Contedor principal con marxes
        self.vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.vbox.set_margin_top(10)
        self.vbox.set_margin_bottom(10)
        self.vbox.set_margin_start(10)
        self.vbox.set_margin_end(10)
        self.add(self.vbox)

        # --- HeaderBar (Barra superior) ---
        hb = Gtk.HeaderBar(title="Plantilla do Primeiro Equipo")
        hb.set_show_close_button(True)
        self.set_titlebar(hb)

        self.btn_novo = Gtk.Button(label="Fichar Xogador")
        self.btn_novo.get_style_context().add_class("suggested-action")
        self.btn_novo.connect("clicked", self.on_fichar_clicked)
        hb.pack_start(self.btn_novo)

        self.btn_borrar = Gtk.Button(label="Baixa Médica/Baja")
        self.btn_borrar.set_sensitive(False)
        self.btn_borrar.connect("clicked", self.on_borrar_clicked)
        hb.pack_end(self.btn_borrar)

        # --- TreeView (Táboa de xogadores) ---
        # ID, Nome, Posición, Dorsal, Lesionado (bool), Nacionalidade
        self.liststore = Gtk.ListStore(int, str, str, int, bool, str)
        self.treeview = Gtk.TreeView(model=self.liststore)

        # Definición de columnas con renderers adecuados
        for i, titulo in enumerate(["ID", "Nome", "Posición", "Dorsal", "Lesionado", "Nacionalidade"]):
            if i == 4:  # Renderer para o Booleano (Checkbox na táboa)
                renderer = Gtk.CellRendererToggle()
                col = Gtk.TreeViewColumn(titulo, renderer, active=i)
            else:
                renderer = Gtk.CellRendererText()
                col = Gtk.TreeViewColumn(titulo, renderer, text=i)
            self.treeview.append_column(col)

        self.treeview.get_selection().connect("changed", self.on_seleccion_cambiada)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(self.treeview)
        self.vbox.pack_start(scroll, True, True, 0)

        self.actualizar_taboa()
        self.show_all()

    def actualizar_taboa(self):
        """Recarga os datos dende a base de datos."""
        self.liststore.clear()
        for x in self.db.obtener_todos():
            # Traducimos o 0/1 da BD a True/False para o TreeView
            self.liststore.append([x[0], x[1], x[2], x[3], bool(x[4]), x[5]])

    def on_seleccion_cambiada(self, seleccion):
        """Habilita o botón de borrar só se hai selección."""
        model, treeiter = seleccion.get_selected()
        self.btn_borrar.set_sensitive(treeiter is not None)

    def on_fichar_clicked(self, widget):
        """Abre o formulario de alta de xogador."""
        dialogo = DialogoFichaxe(self)
        if dialogo.run() == Gtk.ResponseType.OK:
            datos = dialogo.get_datos()
            self.db.insertar(datos)
            self.actualizar_taboa()
        dialogo.destroy()

    def on_borrar_clicked(self, widget):
        """Elimina un xogador con confirmación."""
        model, treeiter = self.treeview.get_selection().get_selected()
        if treeiter:
            nome = model[treeiter][1]
            confirm = Gtk.MessageDialog(
                transient_for=self,
                message_type=Gtk.MessageType.QUESTION,
                buttons=Gtk.ButtonsType.YES_NO,
                text=f"¿Estás seguro de dar de baixa a {nome}?"
            )
            if confirm.run() == Gtk.ButtonsType.YES:
                self.db.eliminar(model[treeiter][0])
                self.actualizar_taboa()
            confirm.destroy()


class DialogoFichaxe(Gtk.Dialog):
    """Formulario para engadir xogadores con controis variados."""

    def __init__(self, parent):
        super().__init__(title="Novo Fichaxe", transient_for=parent, flags=0)
        self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, "Fichar", Gtk.ResponseType.OK)
        self.set_default_size(350, 400)

        area = self.get_content_area()
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, margin=20)
        area.add(grid)

        # Controis variados (Requisito 40%)
        self.entry_nome = Gtk.Entry(placeholder_text="Nome completo")

        self.combo_pos = Gtk.ComboBoxText()
        for p in ["Porteiro", "Defensa", "Centrocampista", "Dianteiro"]: self.combo_pos.append_text(p)
        self.combo_pos.set_active(0)

        self.spin_dorsal = Gtk.SpinButton.new_with_range(1, 99, 1)
        self.check_lesion = Gtk.CheckButton(label="Atópase lesionado?")

        # RadioButtons para Nacionalidade (Exemplo de Gtk.RadioButton)
        self.radio_eu = Gtk.RadioButton.new_with_label(None, "Comunitario (EU)")
        self.radio_ext = Gtk.RadioButton.new_with_label_from_widget(self.radio_eu, "Extracomunitario")

        self.txt_obs = Gtk.TextView()
        self.txt_obs.set_wrap_mode(Gtk.WrapMode.WORD)

        # Layout no Grid
        grid.attach(Gtk.Label(label="Nome:"), 0, 0, 1, 1)
        grid.attach(self.entry_nome, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Posición:"), 0, 1, 1, 1)
        grid.attach(self.combo_pos, 1, 1, 1, 1)
        grid.attach(Gtk.Label(label="Dorsal:"), 0, 2, 1, 1)
        grid.attach(self.spin_dorsal, 1, 2, 1, 1)
        grid.attach(self.check_lesion, 1, 3, 1, 1)
        grid.attach(self.radio_eu, 1, 4, 1, 1)
        grid.attach(self.radio_ext, 1, 5, 1, 1)

        sw = Gtk.ScrolledWindow()
        sw.set_min_content_height(80)
        sw.add(self.txt_obs)
        grid.attach(Gtk.Label(label="Notas:"), 0, 6, 1, 1)
        grid.attach(sw, 1, 6, 1, 1)

        self.show_all()

    def get_datos(self):
        """Recolle os datos para a base de datos."""
        buffer = self.txt_obs.get_buffer()
        nac = "Comunitario" if self.radio_eu.get_active() else "Extracomunitario"
        return (
            self.entry_nome.get_text(),
            self.combo_pos.get_active_text(),
            int(self.spin_dorsal.get_value()),
            int(self.check_lesion.get_active()),
            nac,
            buffer.get_text(buffer.get_start_iter(), buffer.get_end_iter(), False)
        )


if __name__ == "__main__":
    app = AppClub()
    app.connect("destroy", Gtk.main_quit)
    Gtk.main()