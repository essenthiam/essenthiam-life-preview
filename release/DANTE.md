# Essenthiam Life 5.1 · Flourish & Grace

## Dictamen para Dante

**Paquete de actualización preparado. Publicación pendiente de verificación y autorización.** No se publicó, no se fusionaron ramas ni se modificaron Firebase, cuentas o licencias. Coste adicional de preparación de $0.

La referencia recuperada del historial del repositorio autorizado es `4e85dc4bb7e7854e2b2762e6acacd70f3af349d5`. Contiene la identidad de Essenthiam Life y la configuración web del proyecto original. La candidata de Preview se identifica por `a96d4bb3ff73e883d42cd33b03fbc7da2289910d`. El ensamblador incorpora sus correcciones locales, biométricas, visuales y de concurrencia sobre la referencia original. No se ha consultado el sitio real ni se ha confirmado que la referencia coincida con la producción actual.

**No publicar la raíz de la rama ni el ZIP completo de entrega.** La raíz sigue siendo Preview. La única carga de actualización son los ocho archivos de Actualizar-5.1.zip. Reversion-4e85dc4.zip es la copia exacta de referencia, válida para volver atrás solo si coincide con la versión anterior confirmada. El paquete no incluye credenciales privadas, cuentas de prueba, datos de usuarias, reglas para instalar ni asistentes de activación.

## Qué conserva la actualización

| Área | Comportamiento |
|---|---|
| Instalación | Mismo manifest.json, id, scope, start_url, iconos, rutas relativas, drive.html y drive.js. Deben conservarse protocolo, dominio, puerto, directorio de instalación y URL del service worker. No se solicita reinstalación. |
| Datos locales | Mantiene essenthiam-life-v1, el identificador de refugio terminado en -faith-beta-41, borradores, vínculo de cuenta, sesión -session-24 y biometría -prf-v1. No copia datos desde Preview, no vacía localStorage y no cambia las claves por actualizar. |
| Cifrado | AES-256-GCM y PBKDF2-SHA256 con 600 000 iteraciones. Respaldos locales v1, envolturas de contraseña y recuperación v2, hash de integridad del manifiesto v3. No se reduce el coste criptográfico. |
| Cuenta | Mantiene el proyecto original essenthiam-life y los UID. Reutiliza la sesión cifrada anterior. Si Google revoca una sesión se inicia sesión con la cuenta existente. Una sesión revocada no obliga a crear otra cuenta. |
| Biometría | Mantiene la asociación PRF, el origen y los datos autenticados del refugio. Si el dispositivo pierde la credencial, utilizar la contraseña y volver a habilitar biometría en Ajustes. No se puede trasladar una credencial entre orígenes. |
| Fundadoras | Una membresía activa con rol founder se reconoce antes de cualquier comprobación de días de prueba. Una cuenta existente sin membresía verificable no se convierte automáticamente en una prueba. No hay creación de un segundo lote de códigos. Se conserva la recuperación del lote privado existente para la administradora. |
| Personalización | 24 paletas, Mi Estudio, acabados, portada, perfil, galerías y colores independientes del encabezado. Se conserva el flujo de módulos y se evita ofrecer el registro de una toma si no hay medicamento ocasional activo. |
| Caché | El worker distingue ámbito y versión. Comprueba SHA-256 de los siete recursos antes de activar la nueva caché. No borra la caché anterior, otras aplicaciones o datos de usuarias. Los formularios abiertos no se recargan a la fuerza. |

## Sincronización y reglas

Se mantiene el protocolo de la referencia, con rutas vaults/{uid} y vaults/{uid}/chunks/{id}. Los respaldos mayores de 600 000 caracteres se fragmentan, hasta nueve partes y 5 400 000 caracteres. El cliente comprueba la versión updateTime, el hash y la longitud, y agrupa sustitución y limpieza en un commit. Se rechazan cambios locales detectados mientras se prepara la escritura. Las modificaciones incompatibles o sin base verificable requieren conciliación. Si se agota la cuota local, conservar la ventana abierta y exportar el respaldo de emergencia.

**No desplegar firestore.rules de este PR ni el esquema 4 de Preview.** En el emulador, las reglas de Preview denegaron la primera lectura de admins/{uid} que necesita la referencia. Las reglas originales no están en el repositorio autorizado. La precondición de versión del cliente original no garantiza por sí sola que el servidor rechace a otro cliente que la omita. No se atribuye a producción la protección de revisión y nonce que sí se probó en Preview.

El verificador opcional reglas.py usa exclusivamente el emulador en loopback con datos inventados. Comprueba lecturas de licencias, acceso entre cuentas y denegación de autoascenso. Pasó con reglas mínimas de ensayo. Con las reglas exportadas originales hay que comprobar además los commits de actualización condicional, eliminación de partes obsoletas, suspensión, cuenta administradora y restauración. No sustituye la auditoría de esas reglas.

## Evidencia y límites

- Esther comunicó seis pruebas físicas satisfactorias en Preview. Cubrieron sincronización PC–Android, biometría Android, uso sin conexión, conflictos, aislamiento y restauración cifrada. No se repitieron en producción.
- La regresión de Preview terminó sin errores. Incluyó 88 aserciones REST en el emulador, 15 escenarios del asistente, 25 vistas en tres anchos, 52 envíos de formularios, cuota, conflictos, PRF virtual, recuperación y actualización.
- Con los ZIP de producción, Chromium rechazó una actualización incompleta. Después actualizó un perfil existente sin reinstalación, abrió el refugio sin red mediante la credencial PRF anterior y conservó el contenido de localStorage sin cambios. Se verificaron la sesión, el acceso por código de recuperación ficticio y las 24 paletas.
- La simulación de la API original comprobó 15 identidades ficticias con membresías antiguas, una suspendida y otra ausente. Verificó inicio de sesión, lectura y escritura v2/v3, conflicto de versión, parte faltante y limpieza. No escribió fuera del refugio de prueba. No consultó los 15 registros reales.
- El primer ensayo con información familiar previa encontró un formulario vacío de toma ocasional. La repetición tras corregirlo pasó 54 envíos sobre el perfil migrado. La reversión abrió datos nuevos con la contraseña original. El navegador de migración no realizó solicitudes externas.
- El ensayo no certifica la sesión real de Auth, el proveedor físico de biometría, la transferencia real a Drive, las cuotas disponibles, la coincidencia del servidor actual ni las reglas desplegadas. No hay garantía de coste operativo de terceros si cambia el plan o el consumo. No se requiere contratar servicios para el paquete.

## Controles previos obligatorios para autorizar el lanzamiento

1. Obtener por vía autorizada la copia estática actualmente instalada y la exportación de sus reglas, sin datos personales ni secretos. Comprobar los ocho archivos contra la referencia. Si hay diferencias, detener el lanzamiento, revisar la diferencia y crear de nuevo el paquete y su reversión. El mismo control se aplica si cambia la URL efectiva, el ámbito de la PWA o el proyecto de Firebase.
2. Confirmar mediante un responsable autorizado, sin publicar UID ni códigos, que las 15 membresías vitalicias siguen activas, que las reglas originales respetan esa condición y que no se ejecutará ningún proceso de altas o canjes. Si la copia de reglas no supera la revisión, detenerse. Cualquier modificación del servidor requiere autorización independiente.
3. Conservar la versión completa previa y sus ajustes de alojamiento. Verificar un respaldo cifrado por dispositivo con datos pendientes. Finalizar la conciliación antes del cambio. No eliminar copias locales ni cachés para liberar espacio durante una incidencia.
4. Validar el paquete exacto en un entorno aislado con reglas equivalentes y datos ficticios. Confirmar Auth, reanudación, credenciales físicas, Drive si está configurado, bloqueo, ediciones simultáneas y recuperación. No usar las credenciales ni los códigos de usuarias reales para ensayos.
5. Solo con autorización expresa posterior, realizar el reemplazo estático en el mismo origen y ruta, de forma atómica si es posible. Si el alojamiento no es atómico, publicar los recursos primero y sw.js al final. Mantener revalidación de sw.js e index.html, sin transformar los archivos, inyectar scripts o reescribir rutas hacia HTML. No ejecutar ningún despliegue de reglas, Firebase, Colab ni cambio de plan desde esta entrega.
6. Abrir con conexión, dejar terminar la actualización y volver a abrir tras guardar los formularios. Validar que no se piden nuevas cuentas ni códigos de fundadora. Ante una solicitud inesperada de alta, no continuar con el registro.

## Reversión

Detener el despliegue ante errores de apertura, pérdida de sesión masiva, roles incorrectos, contenido inesperado, fallos repetidos de sincronización o problemas de caché. Conservar cada dispositivo con cambios sin sincronizar. Si hay riesgo de propagación, pasar esos dispositivos a modo avión y exportar copias cifradas antes de cerrar la aplicación.

Con autorización, restaurar en el mismo origen los archivos exactos verificados antes del cambio, incluido el service worker anterior. Revalidar la caché del alojamiento sin borrar datos del sitio. Reabrir con conexión una vez comprobados los respaldos y verificar contraseña, sesiones, datos recientes, licencias y reapertura sin conexión. No restablecer Firestore ni importar por encima de cambios más recientes. La reversión estática no revierte escrituras ya confirmadas en la nube. Conservar versiones divergentes hasta conciliación.

## Reproducción técnica

En el repositorio con historial completo, ejecutar `python release/package.py CARPETA` para producir los ZIP y el inventario. Ejecutar `python tests/migration.py` y `python tests/run.py` para las dos baterías. Ningún script de este paquete publica.

Dentro del directorio de entrega, ejecutar `python verificar.py CARPETA_DE_LA_VERSION_ACTUAL` para comprobar hashes y comparación estática. Para revisar una copia de reglas, ejecutar `python reglas.py REGLAS_EXPORTADAS EMULADOR_JAR` con Java 21 y el emulador oficial 1.19.8 verificado. El resultado positivo es necesario pero insuficiente para autorizar producción.
