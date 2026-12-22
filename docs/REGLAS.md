# Reglas del autodiagnóstico

Lo que el sistema debe hacer, en palabras de negocio. Las escribió Claude
leyendo el código el 22/12/2026; José las valida. Cada regla tiene su prueba
automática, y un cambio que rompa una regla no pasa a main.

| Regla | Qué hace el sistema | Prueba |
| --- | --- | --- |
| R1 | Todo "sí" da 100% y las 5 categorías en verde; todo "no" da 0% y todas en rojo (3 Major, 2 Minor) | tests/test_diagnostico.py |
| R2 | Cada respuesta vale: sí 2, parcial 1, no 0. Cada categoría tiene 2 preguntas (máximo 4 puntos) | tests/test_diagnostico.py |
| R3 | Color por categoría, con 2 preguntas (4 puntos): 3 o 4 puntos verde, 2 puntos ámbar, 0 o 1 punto rojo. En el código los cortes son 75% y 40% | tests/test_diagnostico.py |
| R4 | Una pregunta sin responder o con un valor desconocido cuenta como "no" | tests/test_diagnostico.py |
| R5 | Una categoría roja o ámbar trae su texto, su acción y su Form; una verde no trae brecha | tests/test_diagnostico.py |
| R6 | Las categorías, Forms, acciones y textos del sitio y del backend son los mismos | tests/test_espejo_sitio.py |
| R7 | Un envío correcto genera el PDF, lo manda por correo y recién después guarda la fila | tests/test_api.py |
| R8 | Un correo recibe un solo reporte gratis, sin importar mayúsculas | tests/test_api.py |
| R9 | Si el correo falla, no se guarda la fila (el agricultor puede volver a intentar) | tests/test_api.py |
| R10 | El puntaje siempre se recalcula en el servidor; el navegador no puede imponerlo | tests/test_api.py |
| R11 | Un correo inválido se rechaza sin enviar nada | tests/test_api.py |

Hechos que hoy no son reglas sino observaciones, para decidir aparte:
- El formulario del sitio no envía el nombre del predio, así que el PDF dice
  "Grower" y la base guarda el predio vacío.
- La página, el PDF y el correo nombran FSQ4.2.
