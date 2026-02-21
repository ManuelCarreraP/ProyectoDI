import sqlite3

class ConexionBD:
    def __init__(self, nome_bd="club_futbol.db"):
        self.nome_bd = nome_bd
        self.crear_taboa()

    def conectar(self):
        return sqlite3.connect(self.nome_bd)

    def crear_taboa(self):
        """Crea a táboa se non existe cos 6 campos de datos."""
        conn = self.conectar()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS xogadores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                posicion TEXT,
                dorsal INTEGER,
                lesionado INTEGER,
                nacionalidade TEXT,
                notas TEXT
            )
        """)
        conn.close()

    def insertar(self, datos):
        """Inserta os 6 campos enviados dende o formulario."""
        conn = self.conectar()
        # Axustado para usar 'lesionado' no canto de 'estado'
        query = "INSERT INTO xogadores (nome, posicion, dorsal, lesionado, nacionalidade, notas) VALUES (?, ?, ?, ?, ?, ?)"
        conn.execute(query, datos)
        conn.commit()
        conn.close()

    def obtener_todos(self):
        """Recupera todos os rexistros para a lista."""
        conn = self.conectar()
        cursor = conn.execute("SELECT id, nome, posicion, dorsal, lesionado FROM xogadores")
        datos = cursor.fetchall()
        conn.close()
        return datos

    def eliminar(self, id_xogador):
        """Borra un xogador polo seu ID."""
        conn = self.conectar()
        conn.execute("DELETE FROM xogadores WHERE id = ?", (id_xogador,))
        conn.commit()
        conn.close()