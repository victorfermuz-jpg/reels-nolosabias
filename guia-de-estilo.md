# Guía de estilo: vídeos de datos curiosos
Basada en los 2 vídeos de referencia ("Dos puertas: la prehistoria o el año un millón" y "Truco para el verano"). Análisis hecho con fotogramas cada 2 s (no escucho el audio).

## Formato
- Vertical 9:16 (1080x1920 al exportar), 30 fps, **30-45 s** (desde el 17-dic-2026).
- Sin cortes negros: cada 2-3 s cambia el plano o hay un movimiento de cámara (zoom lento, paneo, acercamiento a la cara).
- Final en bucle: la última frase enlaza con la primera ("...cuando" → vuelve a la escena inicial) para que se vea dos veces.

## Personajes
- Muñeco "palito": cabeza grande redonda blanca/crema con contorno negro grueso, ojos de punto o con pupila, cejas expresivas, mofletes rosados.
- Gorra de color (azul o roja) como seña de identidad del protagonista; camiseta de color plano o a rayas (amarilla, rayas amarillo/blanco).
- Cuerpo pequeño, piernas y brazos de línea negra; zapatillas blancas.
- Expresiones exageradas que cambian con cada frase (sorpresa, chulería, duda, risa).
- Personajes secundarios con el mismo diseño y un accesorio (gafas, gorro de policía, pelo).

## Fondos
- Ilustración plana o 3D suave, colores saturados y cálidos, mucha profundidad (primer plano, personaje, fondo).
- Cada idea se explica con una "mini escena" visual: corte transversal del suelo, termómetro, túnel, casa en sección.
- Momentos "wow": fondo que gira en espiral o fondo de color sólido con flash ("¡PUM!").

## Texto en pantalla
- Subtítulos de 1-3 palabras, centrados a ~65 % de altura.
- Tipografía sans redondeada muy gruesa (tipo Nunito Black / Baloo), blanca con contorno oscuro fino y sombra suave.
- La palabra clave de cada frase en amarillo (#FFD23F).
- Cifras gigantes como rótulo (43°, 20°, 30 m, +400 AÑOS, m³ = 1 AUTO): blancas o del color del tema, con contorno grueso, entran con rebote.
- Carteles tipo letrero de madera o placa (30.000 a. C.).

## Narración
- Segunda persona o historia con protagonista ("Cavas una zanja...", "A un hombre le dieron a elegir...").
- Gancho en el primer segundo, frases cortas, pausas dramáticas, giro final.
- Voz cercana, ritmo rápido, música de fondo suave y efectos (pop, whoosh, risas).

## Aprendizajes de vídeos hechos
(se rellena tras revisar cada vídeo)

### Vídeo 01 · La miel que no caduca (17-dic-2026)
Lo que funcionó:
- Voz ElevenLabs "Martin Osborne - Polished and Energetic" (castellano), modelo eleven_v4: 62 s para ~160 palabras (~2,6 palabras/s). Escribir los números con letras ("tres mil") para que los lea bien.
- Tiempos por palabra sacados con la transcripción de ElevenLabs (Scribe): subtítulos y cambios de escena cuadran al milisegundo.
- Final en bucle (tumba del año 5026 con tu tarro) enlaza con la primera escena.
Fallos encontrados en la revisión (ya corregidos, no repetir):
- Lo importante de cada escena (la pasa, el rótulo) quedaba tapado por el subtítulo o por otro elemento: los subtítulos van a 1080 px de altura en una sola línea, así que el objeto clave va por encima de 1000 px y los rótulos grandes entre 300 y 1000 px.
- Elementos que se mueven al final de la escena (la abeja) acababan encima del texto: definir siempre dónde termina cada movimiento.
- La zona segura de Reels/Shorts es 288-1248 px en vertical: nada de texto por debajo.
Mejoras para el siguiente:
- Las escenas de más de 5 s (abejas, años, despensa, final) piden un segundo plano o un zoom a cara a mitad, como en la referencia (plano nuevo cada 2-3 s).
- La mitad inferior queda vacía en varias escenas de fondo liso: añadir suelo/decorado.
- Personajes algo pequeños comparados con la referencia: usarlos más grandes y con más cambios de cara.
- Música y efectos generados por código (no hay acceso a bancos de música desde aquí); si Victor quiere música mejor, que pase pistas libres de derechos.
