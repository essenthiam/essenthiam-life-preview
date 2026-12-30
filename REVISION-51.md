# Essenthiam Life 5.1 · Revisión de Preview

**Alcance**. Solo datos ficticios. Esta rama funciona localmente y mantiene en pausa la conexión Firebase. No se debe promover a producción.

## Arquitectura y seguridad

- La SPA está en index.html. Incluye estilos, 24 paletas, módulos, Biblia RV 1909 y lógica de datos. El manifiesto usa rutas relativas. El service worker conserva la aplicación para uso sin conexión. Drive permanece inactivo.
- No hay gestor de dependencias, paquetes externos de ejecución ni reglas de Firestore en esta revisión. No se puede certificar el servidor desde el cliente. La consulta meteorológica opcional envía coordenadas a api.weather.gov. No se ensayó con ubicaciones reales.
- Se conservan el identificador local, el formato v1, AES-256-GCM y PBKDF2-SHA256 con 600 000 iteraciones. La biometría necesita WebAuthn de plataforma con verificación de usuario y PRF. El sistema operativo puede ofrecer PIN. Sin PRF se usa contraseña. El procesamiento Base64 aprovecha las funciones nativas y evita decodificar el mismo cifrado dos veces. No hay medición de velocidad en hardware real.
- El código inicial apuntaba a un proyecto sin evidencia de aislamiento. El filtro de UID del cliente solo actuaba después de enviar credenciales. Se retiró la configuración y la CSP ya no admite esas conexiones. Los datos locales y sesiones anteriores permanecen en el dispositivo. No se crearon códigos ni se consultaron membresías. Preview no escribe licencias.
- Separar rutas de GitHub Pages no separa el almacenamiento del navegador. Usar un origen HTTPS exclusivo. Para habilitar nube se necesita un proyecto de prueba independiente, cuenta ficticia preaprovisionada con membresía de prueba activa, configuración propia, UID, CSP revisada y reglas probadas. Validar propiedad por UID, acceso a fragmentos, denegación entre cuentas, prohibición de cambios de licencias, límites y escrituras condicionales. No reutilizar sesiones ni cuentas de producción.
- El formato remoto v2 usa envolturas por contraseña y recuperación. El manifiesto v3 verifica longitud y hash. Se mantienen precondiciones de versión. Con base verificada se combinan ediciones compatibles. Ante edición y eliminación del mismo registro, base desconocida o cambios incompatibles se retiene el conflicto. Cancelar ambas elecciones manuales conserva las versiones. Si se supera el límite de 350 000 caracteres de la base local puede ser necesaria resolución manual.
- La cuota de localStorage depende del navegador. Un respaldo grande o las dos copias de conflicto pueden agotarla antes del límite remoto. Si falla el guardado, mantener abierta la pestaña y exportar los cambios cifrados. Web Locks coordina guardados ordinarios donde está disponible. Evitar otras pestañas durante restauraciones y cambios de contraseña.

## Migración y reversión

1. Antes del cambio, cerrar otras pestañas, verificar el respaldo en Ajustes y guardar una copia cifrada por dispositivo. Mantener aparte las contraseñas y códigos existentes. Si hay diferencias, conservar cada copia hasta conciliarlas.
2. Probar primero en un perfil desechable. En el mismo origen, actualizar el service worker y reabrir sin borrar almacenamiento. Si cambia el origen, crear un refugio de prueba vacío e importar el respaldo cifrado. Las credenciales biométricas no se trasladan automáticamente.
3. Comprobar registros, fechas, fotografías, documentos, borradores, ajustes, bloqueo y reapertura sin red. Exportar una segunda copia verificada. Conservar los originales. No activar sincronización con datos pendientes ni ejecutar migraciones de membresías. La comprobación de las 15 licencias vitalicias requerirá una auditoría autorizada independiente.
4. Para revertir, exportar antes los cambios recientes. Restaurar la interfaz anterior en una rama con la nube bloqueada, conservar el formato y publicar una revisión de caché nueva en el mismo ámbito. Evitar desplegar directamente la configuración Firebase anterior. Reabrir y comprobar los registros. Si es necesario, ensayar la importación del respaldo en un perfil separado antes de reemplazar la copia activa.

## Pruebas reproducibles

Ejecutar `python tests/check.py` desde la raíz con Chromium, Python, Playwright y el historial que incluye `3fc9f2a`. El servidor se enlaza a loopback. El perfil es temporal. La actualización parte de los archivos originales y termina en la rama actual.

El recorrido comprueba las 25 vistas a 360, 768 y 1366 px. La prueba de módulos crea, modifica y elimina registros representativos a nivel de estado, los renderiza y verifica el ciclo cifrado. Incluye Biblia, menú, eventos, salud, una imagen y una muestra de datos PDF. El Diario tiene además prueba de formulario. El servidor simulado comprueba decisiones, transporte cifrado, fragmentos y conflictos. No prueba autenticación Firebase, reglas desplegadas, validez visual de un PDF ni cada acción de cada formulario.

Pendientes físicos y de integración incluyen Android, Windows Hello, Touch ID, instalación y actualización en dispositivos reales, cuotas reducidas, proveedor de credenciales, contraste visual de todas las combinaciones personalizadas y sincronización con un entorno aislado.
