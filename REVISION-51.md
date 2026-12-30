# Essenthiam Life 5.1 · Revisión de Preview

**Alcance**. Solo datos ficticios. El archivo fuente funciona localmente. Solo el paquete generado para el proyecto de prueba habilita Firebase en su origen dedicado. El despliegue remoto sigue pendiente. Las acciones personales están agrupadas en [ESTHER.md](ESTHER.md).

## Arquitectura y seguridad

- La SPA está en index.html. Incluye estilos, 24 paletas, módulos, Biblia RV 1909 y lógica de datos. El manifiesto usa rutas relativas. El service worker conserva la aplicación para uso sin conexión. Drive permanece inactivo.
- La PWA no carga paquetes externos de ejecución. La fase 2 incorpora reglas de Firestore para un proyecto independiente. No se puede certificar el servidor desde el cliente. La consulta meteorológica opcional envía coordenadas a api.weather.gov. No se ensayó con ubicaciones reales.
- Se conservan el identificador local, el formato v1, AES-256-GCM y PBKDF2-SHA256 con 600 000 iteraciones. La biometría necesita WebAuthn de plataforma con verificación de usuario y PRF. El sistema operativo puede ofrecer PIN. Sin PRF se usa contraseña. El procesamiento Base64 aprovecha las funciones nativas y evita decodificar el mismo cifrado dos veces. No hay medición de velocidad en hardware real.
- El código inicial apuntaba a un proyecto sin evidencia de aislamiento. El filtro de UID del cliente solo actuaba después de enviar credenciales. Se retiró la configuración y la CSP ya no admite esas conexiones. Los datos locales y sesiones anteriores permanecen en el dispositivo. No se crearon códigos ni se consultaron membresías. Preview no escribe licencias.
- Separar rutas de GitHub Pages no separa el almacenamiento del navegador. Usar un origen HTTPS exclusivo. El paquete de prueba incorpora configuración pública de una sola aplicación y valida el origen. La autorización independiente se basa en previewAccess y se comprueba en las reglas del servidor. No requiere ninguna membresía auténtica. No reutilizar sesiones ni cuentas de producción.
- La representación lógica v2 conserva las envolturas por contraseña y recuperación. El transporte de Preview usa el esquema 4. Se mantienen precondiciones de versión. Con base verificada se combinan ediciones compatibles. Ante edición y eliminación del mismo registro, base desconocida o cambios incompatibles se retiene el conflicto. Cancelar ambas elecciones manuales conserva las versiones. Si se supera el límite de 350 000 caracteres de la base local puede ser necesaria resolución manual.
- La cuota de localStorage depende del navegador. Un respaldo grande o las dos copias de conflicto pueden agotarla antes del límite remoto. Si falla el guardado, mantener abierta la pestaña y exportar los cambios cifrados. Web Locks coordina guardados ordinarios donde está disponible. Evitar otras pestañas durante restauraciones y cambios de contraseña.

## Migración y reversión

1. Antes del cambio, cerrar otras pestañas, verificar el respaldo en Ajustes y guardar una copia cifrada por dispositivo. Mantener aparte las contraseñas y códigos existentes. Si hay diferencias, conservar cada copia hasta conciliarlas.
2. Probar primero en un perfil desechable. En el mismo origen, actualizar el service worker y reabrir sin borrar almacenamiento. Si cambia el origen, crear un refugio de prueba vacío e importar el respaldo cifrado. Las credenciales biométricas no se trasladan automáticamente.
3. Comprobar registros, fechas, fotografías, documentos, borradores, ajustes, bloqueo y reapertura sin red. Exportar una segunda copia verificada. Conservar los originales. No activar sincronización con datos pendientes ni ejecutar migraciones de membresías. La comprobación de las 15 licencias vitalicias requerirá una auditoría autorizada independiente.
4. Para revertir, exportar antes los cambios recientes. Restaurar la interfaz anterior en una rama con la nube bloqueada, conservar el formato y publicar una revisión de caché nueva en el mismo ámbito. Evitar desplegar directamente la configuración Firebase anterior. Reabrir y comprobar los registros. Si es necesario, ensayar la importación del respaldo en un perfil separado antes de reemplazar la copia activa.

## Fase 3 · Candidata rc4

El código fuente permanece sin proyecto ni clave API. El generador tools/build.py verifica el formato del identificador de Preview, el ID de aplicación y el número de proyecto que devuelve la CLI. Calcula el hash CSP del script final y prepara solo ocho archivos. El dominio web.app del proyecto separa cookies, almacenamiento, credenciales y trabajadores de servicio del origen anterior. La aplicación añade el host a las claves de ese almacenamiento y vincula la sesión cifrada al proyecto. La caché rc4 usa el ámbito completo. Las antiguas rc1 y rc2 de Preview se retiran por nombre exacto. La prueba de aislamiento conserva dos cachés testigo.

Las reglas de firestore.rules dan acceso únicamente al UID autenticado y activo bajo preview/v51/vaults/{uid}. El cliente puede consultar su autorización, pero no alterarla. Se deniegan los listados, la eliminación de la raíz y las escrituras de membresías y códigos. La regla de forma y tamaño no demuestra que el contenido esté cifrado. El cliente verifica AES-GCM, estructura, longitud y hash de fragmentos. El cliente sigue enviando currentDocument.updateTime. Las reglas además exigen revisión inicial 1 o incremento exacto de una unidad y el nonce de la versión anterior. Cada versión lleva un nuevo nonce hexadecimal. Una escritura obsoleta sin precondición REST sigue siendo rechazada.

### Integridad y limpieza

El esquema 4 separa los metadatos del texto cifrado. La raíz exige el conjunto exacto de campos, revisión, referencia previa, formato de sal, IV, envolturas, longitud y digest. En el mismo commit, getAfter y existsAfter exigen los índices necesarios entre 0 y 5 y la ausencia de los restantes. Cada parte binaria lleva revisión, tamaño acotado y SHA-256 comprobado por las reglas. No se permiten cambios aislados en fragmentos. El cliente comprueba también la longitud exacta Base64, el hash conjunto y AES-GCM durante la apertura.

El límite es 5 400 000 caracteres Base64 de cifrado, equivalentes a un máximo de 4 050 000 bytes, en seis partes de 675 000 bytes. El transporte REST representa los bytes como Base64. Los documentos de Firestore los almacenan en binario. La prueba inicial con texto superó el límite gRPC de 4 MiB del emulador. El formato binario pasó la prueba máxima. Al reducir el tamaño se sobrescriben los índices vivos y se eliminan solo los sobrantes en la misma operación. Se verificó la transición de seis partes a una, el rechazo de la limpieza incompleta y la conservación de los seis documentos después del rechazo.

**Límites de seguridad.** El control de concurrencia evita reutilizar una revisión anterior. Un titular autorizado que consulte la versión actual puede construir una escritura nueva con material antiguo o corrupto y checksums coherentes. Firestore no tiene las claves para autenticar el contenido ni puede determinar la intención de edición. Se requieren respaldos independientes. Las lecturas auxiliares de las reglas computan para las cuotas. No se comprobó la cuota diaria del servicio real.

La candidata está destinada a una base nueva. No convierte ni borra documentos de los esquemas remotos anteriores. Ante un documento antiguo o incompleto, la lectura se detiene antes de reemplazarlo. La compatibilidad verificada corresponde a los respaldos locales cifrados y a la actualización de la PWA.

### Activación independiente

El proyecto el51-890a29e26a-preview ya existe. Esther confirmó Firebase activado manualmente, plan Spark y dos cuentas ficticias. El cuaderno anterior omitía el proyecto de cuota y descartaba ErrorInfo al recibir un 403. La causa exacta del rechazo de Google no quedó registrada. El asistente 3ce493e fija el destino en Colab, ADC y la cabecera x-goog-user-project, solicita el ámbito cloud-platform y comprueba permisos mediante testIamPermissions y la lectura efectiva de Firebase. Si Firebase Management API está desactivada, solo intenta habilitarla tras comprobar la identidad del proyecto consumidor. No crea proyectos ni modifica IAM o facturación.

La reanudación comprueba recursos existentes, verifica la configuración web, evita duplicar las reglas ya publicadas y conserva el estado de los accesos. Se comprueban diez archivos de a96d4bb mediante SHA-256. Las pruebas locales no sustituyen la autorización de la cuenta administradora. El acceso y la publicación reales siguen pendientes.

Las rutas nuevas no leen las bóvedas remotas de la aplicación anterior. El mecanismo previsto para migrar entre orígenes es el respaldo cifrado. Las sesiones y credenciales biométricas son específicas del origen. La desactivación de un UID impide consultas posteriores protegidas y no borra los datos locales ya entregados.

## Verificación reproducible

Ejecutar `python tests/run.py` desde la raíz con Python 3, Playwright, Chromium en PATH, Java 21 y un historial que incluya 3fc9f2a y d142c0f. El ejecutor descarga el emulador oficial 1.19.8, comprueba su SHA-256 y utiliza un puerto temporal de loopback. La variable FIRESTORE_JAR permite reutilizar una copia con el mismo hash. No requiere credenciales de Firebase. No se despliega nada.

| Prueba | Evidencia y alcance |
|---|---|
| Asistente | 15 escenarios de reanudación con servicios simulados y prueba de ambos bloques, incluida la invalidación de la sesión tras un error de cuota |
| Paquete | CLI simulada, identidad de proyecto y aplicación, archivos inesperados, destino de publicación y CSP |
| Reglas | 88 aserciones REST, incluidas preparación y comprobaciones de dos identidades, acceso anónimo, terceros, desactivación, licencias y tamaños de fragmento |
| Integración | Dos perfiles de Chromium, Auth simulada y Firestore emulado. Escritura de fragmentos cifrados, descarga, sustitución por copia pequeña y rechazo de una versión obsoleta |
| Formularios | 52 envíos mediante requestSubmit con validación, cambio de estado y verificación conjunta tras descifrar. Incluyen 11 tipos de registro de salud, ficha, toma ocasional, finanzas, agenda clásica y centralizada. Diario tiene además creación, edición y eliminación por interfaz |
| Resiliencia | Cuota local agotada en perfil desechable, copia anterior intacta, exportación y descifrado de cambios pendientes, reintento, respaldo truncado, recuperación incorrecta y UID distinto |
| Regresión | 25 vistas en 360, 768 y 1366 px, 24 paletas, galería, perfil, actualización desde 3fc9f2a, dos pestañas, acceso sin conexión, PRF virtual y contraseña |
| Conflictos | Ediciones independientes, colisión de ID, cambios incompatibles, doble eliminación, eliminación frente a edición, base desconocida, versión remota ausente y cancelación |

Las pruebas de formularios cubren envíos representativos de las variantes identificadas. No certifican todas las combinaciones de campos, accesibilidad, gestos físicos, opciones de edición y eliminación ni la lectura visual de los PDF. Se comprobó una muestra de datos PDF y una imagen en el transporte simulado. No se alteraron las 15 membresías ni se comprobó su estado en producción.

## Pendientes de integración real

Quedan pendientes la confirmación de acceso desde Colab, Auth con renovación real de tokens, publicación y límites del servicio real. La prueba de cuota local no representa los límites diarios de Firestore. También faltan Android y autenticadores físicos, instalación de la PWA y comprobación visual en hardware real.

## Rendimiento histórico de la fase 2

Chromium 156.0.8078.79 en Cloud. Medianas de cinco repeticiones después de una de calentamiento con un borrador sintético de 500 000 caracteres. Los tiempos incluyen las operaciones de serialización correspondientes. El descifrado incluye derivación de contraseña. El cifrado reutiliza la clave ya derivada.

| Revisión | Descifrar y validar | Cifrar |
|---|---:|---:|
| 3fc9f2a | 405,9 ms | 53,7 ms |
| d142c0f | 155,4 ms | 4,2 ms |
| Fase 2 | 184,9 ms | 5,9 ms |

En la ejecución de la fase 2 esta versión tardó más que la fase 1. En otra ejecución dio 127,8 ms frente a 177,5 ms al descifrar. La variación del entorno impide atribuir una mejora o regresión estable a la fase 2. Esto no mide la apertura completa de la PWA. Se mantienen PBKDF2-SHA256 con 600 000 iteraciones y AES-256-GCM.

## Medición de la candidata rc4

En la última ejecución completa de tests/run.py, Chromium 156 registró medianas de 126,9 ms para descifrar y validar y 3,9 ms para cifrar la muestra. En la ejecución anterior de esta candidata fueron 165,9 ms y 5,4 ms. Los tiempos corresponden al equipo virtual y no predicen el rendimiento en un teléfono. Se mantuvieron los parámetros criptográficos.
