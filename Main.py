import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk
from conexionBD import ConexionBD

# Estilo visual CSS para botóns e fondo
STYLE = b"""
    window { background-color: #f0f2f5; }
    .btn-fichar { background: #28a745; color: white; border-radius: 5px; font-weight: bold; padding: 6px; }
    .btn-baixa { background: #dc3545; color: white; border-radius: 5px; font-weight: bold; padding: 6px; }
"""


class AppClub(Gtk.Window):
    """Xanela principal para a xestión da plantilla."""

    def __init__(self):
        super().__init__(title="Xestión Deportiva - Club de Fútbol")
        self.set_default_size(900, 600)
        self.set_border_width(15)
        self.db = ConexionBD()  # Inicializa a conexión coa BD

        # Aplicar estilo CSS
        style_provider = Gtk.CssProvider()
        style_provider.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        self.add(self.vbox)

        self.crear_formulario()
        self.crear_taboa()
        self.actualizar_taboa()  # Carga inicial de datos
        self.show_all()

    def crear_formulario(self):
        """Crea a zona de entrada de datos."""
        grid = Gtk.Grid(column_spacing=10, row_spacing=10)

        self.ent_nome = Gtk.Entry(placeholder_text="Nome completo...")
        adj = Gtk.Adjustment(value=1, lower=1, upper=99, step_increment=1)
        self.ent_dorsal = Gtk.SpinButton(adjustment=adj)

        self.combo_pos = Gtk.ComboBoxText()
        for p in ["Porteiro", "Defensa", "Medio", "Dianteiro"]:
            self.combo_pos.append_text(p)
        self.combo_pos.set_active(0)

        self.chk_lesionado = Gtk.CheckButton(label="Lesionado")

        btn_fichar = Gtk.Button(label="Rexistrar Fichaxe")
        btn_fichar.get_style_context().add_class("btn-fichar")
        btn_fichar.connect("clicked", self.on_fichar_clicked)

        btn_baixa = Gtk.Button(label="Baixa Definitiva")
        btn_baixa.get_style_context().add_class("btn-baixa")
        btn_baixa.connect("clicked", self.on_baixa_clicked)

        grid.attach(Gtk.Label(label="Nome:"), 0, 0, 1, 1)
        grid.attach(self.ent_nome, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Posición:"), 2, 0, 1, 1)
        grid.attach(self.combo_pos, 3, 0, 1, 1)
        grid.attach(Gtk.Label(label="Dorsal:"), 0, 1, 1, 1)
        grid.attach(self.ent_dorsal, 1, 1, 1, 1)
        grid.attach(self.chk_lesionado, 2, 1, 1, 1)
        grid.attach(btn_fichar, 0, 2, 2, 1)
        grid.attach(btn_baixa, 2, 2, 2, 1)

        self.vbox.pack_start(grid, False, False, 0)

    def crear_taboa(self):
        """Configura a TreeView para mostrar os xogadores."""
        self.modelo = Gtk.ListStore(int, str, str, int, str)
        self.treeview = Gtk.TreeView(model=self.modelo)

        titulos = ["ID", "Nome", "Posición", "Dorsal", "Estado"]
        for i, t in enumerate(titulos):
            self.treeview.append_column(Gtk.TreeViewColumn(t, Gtk.CellRendererText(), text=i))

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(self.treeview)
        self.vbox.pack_start(scroll, True, True, 0)

    def on_fichar_clicked(self, widget):
        """Garda o xogador enviando os 6 campos que a BD require."""
        nome = self.ent_nome.get_text().strip()
        pos = self.combo_pos.get_active_text()
        dorsal = int(self.ent_dorsal.get_value())
        # Convertemos o checkbox a 1 (lesionado) ou 0 (dispoñible) para SQLite
        lesionado = 1 if self.chk_lesionado.get_active() else 0

        if nome:
            # Enviamos a tupla de 6 elementos para evitar o erro de bindings
            self.db.insertar((nome, pos, dorsal, lesionado, "Comunitario", "Sen notas"))
            self.actualizar_taboa()  # Actualización inmediata da lista
            self.ent_nome.set_text("")

    def on_baixa_clicked(self, widget):
        """Elimina o xogador seleccionado tras pedir confirmación ao usuario."""
        seleccion = self.treeview.get_selection()
        modelo, iterador = seleccion.get_selected()

        if iterador:
            id_xogador = modelo[iterador][0]
            nome_xogador = modelo[iterador][1]

            # Crear a xanela de confirmación (Diálogo)
            dialogo = Gtk.MessageDialog(
                transient_for=self,
                modal=True,
                message_type=Gtk.MessageType.QUESTION,
                buttons=Gtk.ButtonsType.YES_NO,
                text="Confirmar Baixa Definitiva"
            )
            dialogo.format_secondary_text(f"¿Estás seguro de que queres eliminar a {nome_xogador} da plantilla?")

            # Agardar a resposta do usuario
            resposta = dialogo.run()

            if resposta == Gtk.ResponseType.YES:
                self.db.eliminar(id_xogador)
                self.actualizar_taboa()
                print(f"Sistema: {nome_xogador} foi eliminado correctamente.")

            dialogo.destroy()  # Pechar o diálogo sempre
        else:
            # Aviso se non hai ninguén seleccionado
            aviso = Gtk.MessageDialog(
                transient_for=self, modal=True, message_type=Gtk.MessageType.WARNING,
                buttons=Gtk.ButtonsType.OK, text="Selección baleira"
            )
            aviso.format_secondary_text("Por favor, selecciona un xogador da lista antes de premer 'Baixa'.")
            aviso.run()
            aviso.destroy()
    def actualizar_taboa(self):
        """Recarga os datos dende a BD e convérteos para a TreeView."""
        self.modelo.clear()
        for f in self.db.obtener_todos():
            # Mapeamos o 1/0 a texto "Lesionado/OK" para que se vexa ben
            estado_texto = "Lesionado" if f[4] == 1 else "OK"
            self.modelo.append([int(f[0]), str(f[1]), str(f[2]), int(f[3]), estado_texto])


if __name__ == "__main__":
    app = AppClub()
    Gtk.main()