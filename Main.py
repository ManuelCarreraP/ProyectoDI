import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk
from conexionBD import ConexionBD

# CONFIGURACIÓN ESTÉTICA (CSS)
STYLE = b"""
    window { background-color: #ebedef; } /* Fondo gris moi claro */

    .main-frame { 
        background-color: white; 
        border: 1px solid #d1d1d1; 
        border-radius: 8px; 
    }

    .btn-fichar { 
        background-image: none;
        background-color: #2ecc71; 
        color: white; 
        font-weight: bold; 
        padding: 8px;
        border-radius: 4px;
    }
    .btn-fichar:hover { background-color: #27ae60; }

    .btn-baixa { 
        background-image: none;
        background-color: #e74c3c; 
        color: white; 
        font-weight: bold; 
        padding: 8px;
        border-radius: 4px;
    }
    .btn-baixa:hover { background-color: #c0392b; }

    treeview { 
        border: 1px solid #d1d1d1; 
        border-radius: 4px; 
    }
"""


class AppClub(Gtk.Window):
    """Xanela principal para a xestión de futbolistas."""

    def __init__(self):
        super().__init__(title="Xestión de Plantilla")
        self.connect("destroy", Gtk.main_quit)
        self.set_default_size(950, 650)
        self.set_border_width(20)

        # Conexión á base de datos
        self.db = ConexionBD()

        # Cargamos o estilo visual
        style_provider = Gtk.CssProvider()
        style_provider.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Contedor vertical principal
        self.vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        self.add(self.vbox)

        self.crear_formulario()
        self.crear_taboa()
        self.actualizar_taboa()
        self.show_all()

    def crear_formulario(self):
        """Crea a sección de entrada de datos nun cadro elegante."""
        # Usamos un Frame para agrupar visualmente o formulario
        frame = Gtk.Frame(label=" Datos do Novo Fichaxe ")
        frame.get_style_context().add_class("main-frame")

        grid = Gtk.Grid(column_spacing=15, row_spacing=15)
        grid.set_border_width(15)

        # Entradas de texto e controis
        self.ent_nome = Gtk.Entry(placeholder_text="Nome do xogador...")
        self.ent_nome.set_hexpand(True)

        self.combo_pos = Gtk.ComboBoxText()
        for p in ["Porteiro", "Defensa", "Medio", "Dianteiro"]: self.combo_pos.append_text(p)
        self.combo_pos.set_active(0)

        adj = Gtk.Adjustment(value=1, lower=1, upper=99, step_increment=1)
        self.ent_dorsal = Gtk.SpinButton(adjustment=adj)

        self.chk_lesionado = Gtk.CheckButton(label="En enfermería")

        # Botóns con estilo mellorado
        btn_fichar = Gtk.Button(label="REXISTRAR")
        btn_fichar.get_style_context().add_class("btn-fichar")
        btn_fichar.connect("clicked", self.on_fichar_clicked)

        btn_baixa = Gtk.Button(label="ELIMINAR")
        btn_baixa.get_style_context().add_class("btn-baixa")
        btn_baixa.connect("clicked", self.on_baixa_clicked)

        # Organización do Grid
        grid.attach(Gtk.Label(label="Nome:"), 0, 0, 1, 1)
        grid.attach(self.ent_nome, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Posición:"), 2, 0, 1, 1)
        grid.attach(self.combo_pos, 3, 0, 1, 1)
        grid.attach(Gtk.Label(label="Dorsal:"), 0, 1, 1, 1)
        grid.attach(self.ent_dorsal, 1, 1, 1, 1)
        grid.attach(self.chk_lesionado, 2, 1, 1, 1)
        grid.attach(btn_fichar, 0, 2, 2, 1)
        grid.attach(btn_baixa, 2, 2, 2, 1)

        frame.add(grid)
        self.vbox.pack_start(frame, False, False, 0)

    def crear_taboa(self):
        """Deseña a lista onde se ven os xogadores."""
        # Definimos as columnas: ID, Nome, Pos, Dorsal, Estado
        self.modelo = Gtk.ListStore(int, str, str, int, str)
        self.treeview = Gtk.TreeView(model=self.modelo)

        titulos = ["ID", "Xogador", "Posición", "Dorsal", "Estado"]
        for i, t in enumerate(titulos):
            render = Gtk.CellRendererText()
            col = Gtk.TreeViewColumn(t, render, text=i)
            col.set_resizable(True)
            self.treeview.append_column(col)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(self.treeview)
        self.vbox.pack_start(scroll, True, True, 0)

    def on_fichar_clicked(self, widget):
        """Acción ao premer o botón verde: garda na BD."""
        nome = self.ent_nome.get_text().strip()
        pos = self.combo_pos.get_active_text()
        dorsal = int(self.ent_dorsal.get_value())
        lesionado = 1 if self.chk_lesionado.get_active() else 0

        if nome:
            # Enviamos os 6 datos que a BD require
            self.db.insertar((nome, pos, dorsal, lesionado, "Comunitario", "Sen notas"))
            self.actualizar_taboa()  # Refrescamos a lista visual
            self.ent_nome.set_text("")
        else:
            self.mensaxe_aviso("O nome non pode estar baleiro.")

    def on_baixa_clicked(self, widget):
        """Acción ao premer o botón vermello: diálogo e borrado."""
        sel = self.treeview.get_selection()
        mod, it = sel.get_selected()

        if it:
            # Diálogo de confirmación para o 10 de nota
            dia = Gtk.MessageDialog(transient_for=self, modal=True,
                                    message_type=Gtk.MessageType.QUESTION,
                                    buttons=Gtk.ButtonsType.YES_NO,
                                    text="¿Eliminar xogador?")
            dia.format_secondary_text(f"Vas borrar a {mod[it][1]} permanentemente.")
            res = dia.run()
            if res == Gtk.ResponseType.YES:
                self.db.eliminar(mod[it][0])
                self.actualizar_taboa()
            dia.destroy()
        else:
            self.mensaxe_aviso("Selecciona un xogador primeiro.")

    def actualizar_taboa(self):
        """Carga os datos dende SQLite á pantalla."""
        self.modelo.clear()
        for f in self.db.obtener_todos():
            txt_estado = "🚑 Lesionado" if f[4] == 1 else "⚽ OK"
            self.modelo.append([int(f[0]), str(f[1]), str(f[2]), int(f[3]), txt_estado])

    def mensaxe_aviso(self, texto):
        """Ventá emerxente de erro ou aviso."""
        aviso = Gtk.MessageDialog(transient_for=self, modal=True,
                                  message_type=Gtk.MessageType.WARNING,
                                  buttons=Gtk.ButtonsType.OK, text=texto)
        aviso.run()
        aviso.destroy()


if __name__ == "__main__":
    app = AppClub()
    Gtk.main()