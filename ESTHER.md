# Esther · Activación personal de Preview 5.1

El PR funciona localmente sin una cuenta de Firebase. Estos pasos habilitan la prueba en línea con datos inventados. No uses el proyecto anterior ni importes datos personales. Mantén la rama separada de main.

## 1. Crear el entorno gratuito

1. En [Firebase Console](https://console.firebase.google.com/), inicia sesión con una cuenta bajo tu control. Elige **Crear un proyecto** desde cero. Usa un identificador de la forma `el51-abcdef12-preview`, sustituyendo la parte central por 6 a 16 letras minúsculas o números disponibles. No selecciones un proyecto existente.
2. Desactiva Analytics y confirma que figura **Spark**. No asocies facturación, no aceptes Blaze y no actives App Hosting, Cloud Functions ni Cloud Storage. Si algún paso exige pagar, detente.
3. Registra una aplicación web en ese proyecto. Anota el ID del proyecto y el ID de la aplicación web en formato `1:…:web:…`. Son identificadores públicos. No descargues claves de servicio.
4. En **Firestore Database**, crea la base predeterminada en modo nativo, edición Standard, con reglas iniciales cerradas. Selecciona la región apropiada antes de confirmar. En **Authentication**, habilita correo y contraseña. Crea dos usuarios de prueba con correos ficticios distintos y contraseñas únicas de al menos 12 caracteres. No uses las cuentas de las fundadoras.
5. Copia el UID de cada cuenta dentro de la consola. Para cada una, crea en Firestore un documento de la colección `previewAccess` con el UID exacto como ID y un único campo booleano `active` en `true`. Para suspender la prueba cambia ese valor a `false`. Las copias locales ya descargadas seguirán en sus dispositivos.

## 2. Autorizar y publicar solo la prueba

Desde una copia limpia de la rama revisada `fix/preview-51`, usa Python 3, Node.js 22 o 24 y la [CLI oficial de Firebase](https://firebase.google.com/docs/cli). Inicia sesión en tu propio equipo. No envíes contraseñas, tokens, códigos de recuperación ni archivos privados al chat o a GitHub.

```sh
firebase login
firebase projects:list
```

Comprueba el ID del proyecto nuevo en la consola y confirma otra vez que el plan es Spark. Desde la raíz del repositorio, reemplaza ambos valores de ejemplo en esta única orden. El parámetro de publicación autoriza únicamente Hosting clásico y reglas de la base predeterminada de ese proyecto nuevo.

```sh
python3 tools/build.py --project el51-abcdef12-preview --app 1:123456789:web:abcdef --publish
```

Si hay un error, detente antes de publicar. No cambies el proyecto predeterminado de otra aplicación. No copies archivos a mano a un dominio compartido. El paquete generado solo admite la nube en `https://ID-DEL-PROYECTO.web.app`. No añadas el directorio dist a Git.

## 3. Comprobación personal

- Abre ese mismo dominio en Android y computadora. Usa un perfil de navegador diferente por cuenta. Crea un refugio ficticio, conecta la primera cuenta desde Ajustes y guarda en privado su código de recuperación. Mantén la contraseña como alternativa. Verifica biometría o PIN con un autenticador compatible con PRF.
- Prueba una nota, una foto y un PDF ficticios. Comprueba la sincronización en el segundo dispositivo, la apertura sin red y la recuperación desde un respaldo cifrado en un perfil vacío. Para probar un conflicto edita el mismo registro sin conexión en ambos dispositivos. Conserva las dos copias antes de elegir. Si hay dudas cancela ambas opciones.
- Con la segunda cuenta en otro perfil, confirma que solo ve su propio refugio. Comprueba el uso en Firebase y suspende las pruebas al acercarte a la cuota. Nunca actives facturación por un aviso de cuota.
- Conserva los respaldos originales. Este origen tiene almacenamiento separado. Para la prueba de migración usa exclusivamente una copia ficticia de la versión anterior. No traslades membresías, sesiones, contraseñas de producción ni códigos de las 15 fundadoras.

## 4. Si hay que revertir

Desactiva el acceso de las dos cuentas en previewAccess. Conserva cada respaldo cifrado y no borres el almacenamiento del navegador. Si ya existía una versión segura en ese Hosting de prueba, revierte desde su historial. De lo contrario, deshabilita únicamente ese sitio de prueba desde la consola. No vuelvas a desplegar la versión que apuntaba a la nube anterior.
