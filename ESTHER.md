# Esther · Activar Essenthiam Life 5.1 Preview

[**Abrir el asistente de activación en Google Colab**](https://colab.research.google.com/github/essenthiam/essenthiam-life-preview/blob/1d3a95c61150a18041f9a7edef59e16536296cd8/Activar-Preview.ipynb)

Haz la activación desde una computadora. Después podrás probarla en el teléfono. Solo necesitas el navegador y tu cuenta de Google. No tienes que instalar programas ni escribir comandos.

**Presupuesto de $0.** Usa Colab gratuito y Firebase Spark. No vincules facturación, no elijas Blaze y no aceptes ofertas de pago. Usa exclusivamente datos ficticios. El asistente se ha probado con respuestas simuladas de Google. La primera activación real todavía está pendiente.

## 1. Prepara tu cuenta

1. Abre [Firebase Console](https://console.firebase.google.com/) e inicia sesión. Si Google te presenta sus condiciones, léelas y decide si las aceptas. No abras ninguno de tus proyectos actuales. No crees un proyecto manualmente.
2. Abre el [asistente de esta candidata](https://colab.research.google.com/github/essenthiam/essenthiam-life-preview/blob/1d3a95c61150a18041f9a7edef59e16536296cd8/Activar-Preview.ipynb). Mantén esta pestaña abierta hasta el final. No uses **Ejecutar todas**.
3. Google puede avisarte de que el cuaderno procede de GitHub. Verifica el repositorio **essenthiam/essenthiam-life-preview** y la revisión **1d3a95c**. Puedes consultar el [contenido del asistente](https://github.com/essenthiam/essenthiam-life-preview/blob/1d3a95c61150a18041f9a7edef59e16536296cd8/Activar-Preview.ipynb) antes de autorizarlo.

## 2. Primer botón · Crear

1. En **1 · Crear un proyecto de prueba nuevo**, marca **crear** y pulsa **▶** a la izquierda. Si aparece **Conectar**, usa el entorno gratuito estándar.
2. Google solicitará autorización para gestionar recursos de Cloud en tu cuenta. Es un permiso amplio. Continúa solo desde el enlace verificado. Si te pide una contraseña, introdúcela exclusivamente en el inicio de sesión de Google. No la escribas en el cuaderno ni la envíes a nadie.
3. Espera los tres enlaces. Guarda el ID mostrado, que empieza por **el51-** y termina en **-preview**. El asistente lo elige al azar. No admite el ID de un proyecto anterior.
4. Abre el primer enlace en otra pestaña. Confirma que el ID coincide y que aparece **Spark**. Si no puedes confirmarlo, detente.

## 3. Habilita dos cuentas de prueba

Los enlaces exactos de estas pantallas aparecerán en el primer bloque cuando exista el proyecto.

1. Abre el segundo enlace. En **Authentication → Comenzar → Método de acceso**, elige **Correo electrónico/contraseña**. Activa la primera opción y pulsa **Guardar**. Deja desactivado el acceso mediante enlace sin contraseña.
2. Abre el tercer enlace. En **Usuarios → Agregar usuario**, crea dos cuentas de prueba. Puedes usar **ensayo1@example.com** y **ensayo2@example.com**. Usa contraseñas diferentes de al menos 12 caracteres, exclusivas de esta prueba. Guárdalas en privado.
3. En la tabla **Usuarios** copia el valor de la columna **UID de usuario** de cada cuenta. Son dos identificadores distintos. No copies direcciones de correo, contraseñas ni códigos de recuperación.

## 4. Segundo botón · Publicar

1. Regresa al mismo cuaderno. En **2 · Publicar la candidata**, pega cada identificador en su campo **UID_1** y **UID_2**.
2. Elige la región donde se guardarán los datos de prueba. **us-east1** corresponde a Carolina del Sur, **europe-west1** a Bélgica y **southamerica-east1** a São Paulo. Esta decisión es permanente para la base.
3. Si verificaste Spark, marca **Spark_confirmado** y pulsa **▶** una sola vez. El asistente prepara la base, publica las reglas, habilita los dos UID y publica la aplicación en Firebase Hosting clásico.
4. Espera **Abre tu candidata**. Guarda el enlace que termina en **-preview.web.app** y el enlace de gestión de cuentas. Abre exactamente esa dirección en todos los dispositivos. No uses la dirección anterior de Essenthiam.
5. Al terminar, en Colab elige **Entorno de ejecución → Desconectar y eliminar entorno de ejecución**. No compartas el cuaderno con sus resultados. Puedes revisar los [permisos de tu cuenta de Google](https://myaccount.google.com/connections).

## 5. Prueba física

- **Primer dispositivo.** Crea un refugio ficticio y conecta la primera cuenta en Ajustes. Guarda el código de recuperación en privado. Añade una nota, una foto y un PDF inventados. Espera la confirmación de sincronización y exporta un respaldo cifrado.
- **Segundo dispositivo.** Abre la misma dirección y conecta la primera cuenta en un perfil vacío. Comprueba la nota y los adjuntos. Activa el acceso biométrico y prueba también la contraseña. Algunos dispositivos solo admiten contraseña o PIN.
- **Instalación.** En Chrome para Android usa **⋮ → Añadir a pantalla de inicio → Instalar**. En computadora usa el icono de instalación de la barra de direcciones. Después de abrirla con internet, prueba a abrirla en modo avión.
- **Conflicto.** Cambia la misma nota sin conexión en ambos dispositivos. Reconéctalos uno por uno. Si aparece un conflicto, cancela ambas elecciones para conservar las dos versiones. No elijas una copia antes de verificar los respaldos.
- **Privacidad.** Abre un perfil de navegador distinto y vacío para la segunda cuenta. Comprueba que no aparezcan los registros de la primera.
- **Compatibilidad.** Prueba únicamente un respaldo anterior de datos ficticios en un perfil vacío. El nuevo dominio no importa automáticamente el almacenamiento ni el acceso biométrico anterior.

## Si algo se detiene

Si aparece un error, falta un enlace, se interrumpe Colab o se pide pagar, **no vuelvas a crear el proyecto**. Conserva su ID y el texto del error sin datos privados. Si el mensaje indica explícitamente que Google aún está procesando una operación, pulsa el mismo botón en la misma sesión. Para cualquier otro error, comparte con Dante solo el paso y el mensaje, sin credenciales. La cuenta de Google puede tener restricciones de permisos o de creación de proyectos.

Para detener las pruebas abre el enlace de gestión del segundo bloque. En **Firestore Database → Datos → previewAccess**, cambia el campo **active** de ambos documentos al valor booleano **false**. Esto no borra las copias locales. Conserva los respaldos. Si necesitas retirar el sitio usa la sección **Hosting** únicamente dentro del proyecto nuevo. No toques producción ni las cuentas de las fundadoras.
