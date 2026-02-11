import sqlite3


class ConexionBD:
    """Clase para xestionar a base de datos do club de fútbol."""

    def __init__(self, nombre_bd="club_futbol.db"):
        self.nombre_bd = nombre_bd
        self.crear_tabla()

    def conectar(self):
        """Establece conexión coa base de datos SQLite."""
        return sqlite3.connect(self.nombre_bd)

    def crear_tabla(self):
        """Crea a táboa de xogadores se non existe."""
        query = """
                CREATE TABLE IF NOT EXISTS xogadores \
                ( \
                    id \
                    INTEGER \
                    PRIMARY \
                    KEY \
                    AUTOINCREMENT, \
                    nome \
                    TEXT \
                    NOT \
                    NULL, \
                    posicion \
                    TEXT, \
                    dorsal \
                    INTEGER, \
                    lesionado \
                    INTEGER, \
                    nacionalidade \
                    TEXT, \
                    observacions \
                    TEXT
                ) \
                """
        with self.conectar() as conn:
            conn.execute(query)

    def insertar(self, datos):
        """Inserta un novo xogador na plantilla."""
        query = "INSERT INTO xogadores (nome, posicion, dorsal, lesionado, nacionalidade, observacions) VALUES (?,?,?,?,?,?)"
        with self.conectar() as conn:
            conn.execute(query, datos)

    def obtener_todos(self):
        """Recupera todos os xogadores da base de datos."""
        with self.conectar() as conn:
            return conn.execute("SELECT * FROM xogadores").fetchall()

    def eliminar(self, id_xogador):
        """Elimina un xogador polo seu ID."""
        with self.conectar() as conn:
            conn.execute("DELETE FROM xogadores WHERE id = ?", (id_xogador,))