# Esther · Reanudar la publicación después del 403

**Único proyecto autorizado** `el51-890a29e26a-preview`. Ya existen Firebase, el plan Spark y las dos cuentas de prueba. No repitas el alta ni ejecutes el cuaderno anterior.

[**Abrir el nuevo asistente de reanudación en Colab**](https://colab.research.google.com/github/essenthiam/essenthiam-life-preview/blob/3ce493edf293acb6610672120eed5af2335ecb4f/Activar-Preview.ipynb)

## 1. Cierra la sesión técnica anterior

1. En el cuaderno anterior selecciona **Entorno de ejecución → Desconectar y eliminar entorno de ejecución**. Esto elimina la máquina temporal de Colab. El proyecto y las cuentas se conservan. Cierra esa pestaña.
2. Abre [la consola del proyecto de prueba](https://console.firebase.google.com/project/el51-890a29e26a-preview/overview). Comprueba que figura **Spark**. Fíjate en la cuenta de Google del avatar. Es la cuenta administradora con la que activaste Firebase, distinta de las dos cuentas ficticias.
3. Abre el enlace del nuevo asistente. Si usas varias cuentas, abre ambos enlaces en un perfil del navegador que solo tenga la administradora. El título debe decir **Reanudar Essenthiam Life 5.1**. Si ves una opción para crear un proyecto, cierra el cuaderno, es el anterior.

## 2. Pulsa ▶ en «Conectar y diagnosticar el proyecto existente»

Usa el entorno gratuito de Colab. Si Google avisa de que el archivo procede de GitHub, verifica la [revisión 3ce493e](https://github.com/essenthiam/essenthiam-life-preview/blob/3ce493edf293acb6610672120eed5af2335ecb4f/Activar-Preview.ipynb). Autoriza en la ventana de Google la cuenta administradora. El permiso de Google Cloud es amplio. El asistente limita el destino al proyecto de prueba y no otorga roles.

El asistente fija el proyecto al que se atribuyen las llamadas de Google. Esto no activa facturación. Comprueba el acceso y puede habilitar Firebase Management API si Google confirma que está desactivada en el proyecto autorizado.

**Espera a ver «Acceso a Firebase confirmado para el51-890a29e26a-preview».** Si aparece «DETENIDO», usa la tabla del apartado 4. No pulses el segundo botón todavía.

## 3. Pulsa ▶ en «Reanudar la publicación» solo tras la confirmación

1. Abre [Authentication → Usuarios](https://console.firebase.google.com/project/el51-890a29e26a-preview/authentication/users). Copia el **UID de usuario** de cada una de las dos cuentas de prueba existentes. No crees nuevas cuentas.
2. Pega los dos UID distintos en **UID_1** y **UID_2**. No pegues contraseñas, correos, códigos de recuperación ni claves.
3. Si aún no hay [base de Firestore](https://console.firebase.google.com/project/el51-890a29e26a-preview/firestore), elige la región definitiva. **us-east1** corresponde a Carolina del Sur, **europe-west1** a Bélgica y **southamerica-east1** a São Paulo. Si la base ya existe se conserva su región.
4. Marca **Spark_confirmado** y pulsa ▶ una sola vez. El asistente prepara los servicios necesarios, reutiliza la aplicación web y la base o las crea si faltan, publica las reglas de Preview y configura los dos accesos. Las reglas de prueba sustituirán las anteriores de esa base si difieren. No se reactivan accesos suspendidos.
5. Espera a ver **Abre tu candidata**. Solo entonces abre [la PWA de prueba](https://el51-890a29e26a-preview.web.app) y comprueba [Hosting](https://console.firebase.google.com/project/el51-890a29e26a-preview/hosting). Usa la misma dirección en ambos dispositivos.
6. Desconecta y elimina el entorno temporal de Colab. No compartas el cuaderno con resultados. Puedes revisar los [permisos de tu cuenta de Google](https://myaccount.google.com/connections).

## 4. Si Google vuelve a rechazar la operación

| Resultado | Acción |
|---|---|
| `USER_PROJECT_DENIED`, `SERVICE_USAGE_DENIED` o `CONSUMER_INVALID` | Comprueba la cuenta en [IAM del proyecto](https://console.cloud.google.com/iam-admin/iam?project=el51-890a29e26a-preview). Si falta `serviceusage.services.use`, pide al administrador que revise **Consumidor de Service Usage** (`roles/serviceusage.serviceUsageConsumer`) solo para esa cuenta y proyecto. |
| `ACCESS_TOKEN_SCOPE_INSUFFICIENT` o 401 | Elimina el entorno temporal, vuelve a abrir el asistente y autoriza la cuenta correcta. Si Google bloquea el consentimiento, consulta al administrador de la organización. |
| `SERVICE_DISABLED` | Abre el enlace del servicio indicado en el error. Para [Firebase Management API](https://console.cloud.google.com/apis/library/firebase.googleapis.com?project=el51-890a29e26a-preview) o [Service Usage API](https://console.cloud.google.com/apis/library/serviceusage.googleapis.com?project=el51-890a29e26a-preview), confirma el proyecto y pulsa **Habilitar** solo si está desactivada. Espera unos minutos y repite el bloque 1. |
| `IAM_PERMISSION_DENIED` o `PERMISSION_DENIED` | Comprueba que tienes acceso al [proyecto exacto](https://console.firebase.google.com/project/el51-890a29e26a-preview/settings/iam). El administrador debe revisar el permiso indicado. `firebase.projects.get` permite consultar el proyecto. Publicar requiere permisos adicionales. No concedas el rol Propietario para probar. |
| `SECURITY_POLICY_VIOLATED` o `ORG_RESTRICTION_VIOLATION` | Consulta al administrador de la organización. No desactives las protecciones. |
| 429 o aviso de pago | Espera a que se restablezca la cuota gratuita. No vincules facturación ni cambies a Blaze. |

Si el error continúa, comparte únicamente la línea con el código, el servicio, el motivo y el permiso indicado. No compartas tokens, capturas de usuarios ni el contenido de la sesión. Si la publicación se interrumpió, vuelve al bloque 1 del mismo asistente. Si el aviso dice que Google sigue procesando una operación, repite el mismo bloque en la misma sesión.

## 5. Prueba física

- **Primer dispositivo.** Crea un refugio ficticio y conecta la primera cuenta en Ajustes. Guarda el código de recuperación en privado. Añade una nota, una foto y un PDF inventados. Espera la confirmación de sincronización y exporta un respaldo cifrado.
- **Segundo dispositivo.** Abre la misma dirección y conecta la primera cuenta en un perfil vacío. Comprueba la nota y los adjuntos. Activa el acceso biométrico y prueba también la contraseña. Algunos dispositivos solo admiten contraseña o PIN.
- **Instalación.** En Chrome para Android usa **⋮ → Añadir a pantalla de inicio → Instalar**. En computadora usa el icono de instalación de la barra de direcciones. Después de abrirla con internet, prueba a abrirla en modo avión.
- **Conflicto.** Cambia la misma nota sin conexión en ambos dispositivos. Reconéctalos uno por uno. Si aparece un conflicto, cancela ambas elecciones para conservar las dos versiones. No elijas una copia antes de verificar los respaldos.
- **Privacidad.** Abre un perfil de navegador distinto y vacío para la segunda cuenta. Comprueba que no aparezcan los registros de la primera.
- **Compatibilidad.** Prueba únicamente un respaldo anterior de datos ficticios en un perfil vacío. El nuevo dominio no importa automáticamente el almacenamiento ni el acceso biométrico anterior.

Para suspender las pruebas, en [Firestore → Datos → previewAccess](https://console.firebase.google.com/project/el51-890a29e26a-preview/firestore/data/~2FpreviewAccess) cambia el campo **active** de los dos documentos a **false**. Esto conserva las copias locales. No toques producción ni las cuentas de las fundadoras.
