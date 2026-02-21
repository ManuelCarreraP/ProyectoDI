.. Xestion Club Futbol documentation master file, created by
   sphinx-quickstart on 2026.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

Benvido á documentación de Xestión Club Futbol
==============================================


Esta aplicación permite a xestión integral da plantilla de xogadores dun club de fútbol, 
utilizando Python, GTK3 e SQLite.

.. toctree::
   :maxdepth: 2
   :caption: Contidos:

   modulos

Manual de Uso da Aplicación
===========================

Esta sección explica como utilizar as funcións principais da interface gráfica.

Como engadir un xogador (Alta)
-----------------------------
1. No panel superior "Datos do Novo Fichaxe", escribe o **Nome** do xogador.
2. Selecciona a súa **Posición** no menú desplegable e o seu **Dorsal** co selector numérico.
3. Se o xogador está na enfermaría, marca a casa **"En enfermaría"**.
4. Preme o botón verde **REXISTRAR**. O xogador aparecerá automaticamente na lista inferior.

Como dar de baixa un xogador (Baixa)
------------------------------------
1. Selecciona co rato o xogador que desexas eliminar na táboa de abaixo.
2. Preme o botón vermello **ELIMINAR**.
3. Aparecerá unha xanela de confirmación. Preme en **SÍ** para borrar definitivamente o rexistro da base de datos.

Información Técnica
===================
* **Linguaxe:** Python 3
* **Interface:** PyGObject (GTK+ 3)
* **Base de datos:** SQLite 3 através do módulo `conexionBD.py`.

Índices e táboas
================
* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`