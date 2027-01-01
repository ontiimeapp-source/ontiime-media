# OnTiime Instagram: manual de operación (para sesiones automáticas)

Cuenta: @ontiime.app (app de logística familiar: extraescolares, quién lleva/recoge y a qué hora, calendario de partidos con avisos).
Idioma del contenido: castellano. Explicaciones al dueño: catalán. Tono cercano, situaciones reconocibles de padres, sin jerga.
Marca: navy #0B1624, verde #1FCB85, azul #1E78EB, cian #1FB6F2, fuente Poppins. Dominio: ontiime.app. CTA: "Descárgala gratis desde el enlace de la bio".

## Qué funciona (datos Buffer)
- Solo los Reels salen de los seguidores actuales (~61). Carruseles/imágenes: abasto 2-18 personas, no los priorices.
- Ganxo en forma de pregunta en el primer fotograma (el primer fotograma es la portada). Escenas reales con foto + texto grande.
- 0 seguidores nuevos hasta ahora. El crecimiento real depende de comentarios manuales del dueño y de WhatsApp (no automatizable).

## Reglas
- Todo contenido con fotos/clips generados por IA: `isAiGenerated: true`.
- Nunca nombres de niños, caras identificables ni texto legible inventado. No afirmar funciones no verificadas (p. ej. compartir con abuelos / segundo adulto).
- Buffer plan gratuito: máx. 10 posts programados. Canal Instagram id `6b09cc9b8541f09ecbc58d84`, organización `6b09cb9c0121ba22a562b3be`. Zona horaria Europe/Madrid (+01:00 invierno, +02:00 desde 28/03/2027).
- Buffer solo acepta URLs públicas: sube el mp4 a `posts/<fecha>_<nombre>/reel.mp4` en este repo y usa `https://raw.githubusercontent.com/ontiimeapp-source/ontiime-media/main/posts/<fecha>_<nombre>/reel.mp4`. `thumbnailOffset: 0` (el primer fotograma es la portada). Tras publicarse, borra la carpeta del post.
- Buffer no puede añadir música a posts de imagen ni stickers. La música va dentro del mp4.
- Horas buenas: L-V 08:00 o 17:00-19:00, domingo 20:30. Máx. 1 post/día, 4-5 Reels/semana.

## Herramientas
- `tools/make_photo_reel.py <clave>`: genera un Reel de 13 s (4 fotos con zoom y texto + tarjeta final con app) en `out/`. Edita el diccionario `R` para crear Reels nuevos (escenas: foto, pill, líneas de texto, música).
- Fotos en `assets/photos/` (los nombres con AVOID/crop/blur indican defectos: calendarios con texto inglés falso; rótulo SCHOOL; caja de cereales). Música en `assets/music/*.mp3` (8 piezas originales, 30 s, generadas con `tools/gen2.py`).
- La captura de la app (`assets/app_crop.png`) es antigua ("17 de octubre"). Si el dueño sube una grabación o captura nueva, sustitúyela.
- Requiere: python3 con Pillow, numpy, opencv-python; ffmpeg; fuentes Poppins en /usr/share/fonts/truetype/google-fonts/.

## Rutina semanal (domingo)
1. Métricas: `list_posts` (status sent, includeMetrics) y `get_aggregated_post_metrics` últimos 14 días. Anota abasto por post, seguidores nuevos, comentarios, guardados.
2. Decide: repite el formato/ganxo que más abasto tuvo; evita lo que no. Varía escenas, texto y música (no repitas pieza dos Reels seguidos).
3. Crea y programa 3-4 Reels para la semana siguiente (sin pasar de 10 programados). Escribe caption en castellano con pregunta final, 5 hashtags y CTA.
4. Borra de `posts/` las carpetas de posts ya publicados.
5. Informe corto al dueño (catalán): qué se publicó, números, qué se programa, y qué debe hacer él (15 min/día de comentarios, WhatsApp, grabación de pantalla de la app si falta).

## Variedad visual (regla desde 1/1/2027)
- Dos plantillas: oscura (`tools/make_photo_reel.py`) y clara (`tools/make_light_reel.py`, foto sin degradado + panel claro). Alternarlas: nunca dos Reels seguidos con la misma plantilla ni con la misma foto de portada.
- Alternar también formatos: Reel de foto / carrusel o tarjeta de color plano / clip real / cara con emoción. Lo que mejor ha funcionado: cara humana con emoción (804 visualizaciones) y tarjeta de texto sobre el móvil (184).
- Antes de programar, mira la graella actual (últimos 9 posts) y elige plantilla/foto distintas a las 3 últimas portadas.
