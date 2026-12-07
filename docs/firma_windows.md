# Firma y confianza del ejecutable Windows

El ejecutable generado por PyInstaller es funcional, pero una compilación sin firma digital puede activar Microsoft Defender SmartScreen. La solución no es desactivar la protección ni usar un certificado autofirmado: el ejecutable debe firmarse con una identidad de editor reconocida y mantenerse sin modificaciones después de firmarlo.

## Opciones recomendadas

1. **Microsoft Store mediante MSIX.** Microsoft vuelve a firmar el paquete y es la opción más limpia para evitar advertencias de descarga.
2. **Microsoft Artifact Signing**, antes llamado Trusted Signing. Es la opción recomendada por Microsoft para distribuir un `.exe` fuera de la Store. Requiere validación de identidad y se puede integrar con GitHub Actions.
3. **Certificado OV de firma de código** de una autoridad certificadora reconocida. Se firma el `.exe` con Authenticode y sello de tiempo RFC 3161.

Un certificado EV ya no garantiza evitar SmartScreen de inmediato; la reputación del editor y del hash se construye con el uso. Un certificado autofirmado sirve para pruebas controladas, pero no para distribución pública porque Windows no confía en él por defecto.

## Opción gratuita para este repositorio: SignPath Foundation

Microsoft indica que [SignPath Foundation](https://signpath.org/) ofrece firma gratuita para proyectos open source que cumplan sus requisitos. SignPath mantiene la clave privada en un HSM y firma el artefacto generado por GitHub Actions; no se debe guardar ninguna clave privada en este repositorio.

El workflow `.github/workflows/build-windows.yml` ya incluye una etapa opcional. Para activarla, después de que SignPath apruebe el proyecto y se configure el proyecto de firma, hay que crear en GitHub:

- Un secreto `SIGNPATH_API_TOKEN`.
- Variables de repositorio `SIGNPATH_ENABLED=true`, `SIGNPATH_ORGANIZATION_ID`, `SIGNPATH_PROJECT_SLUG` y `SIGNPATH_SIGNING_POLICY_SLUG`.
- El acceso de la aplicación GitHub de SignPath al repositorio, si SignPath lo solicita.

Mientras `SIGNPATH_ENABLED` no sea `true`, el workflow sigue generando el ejecutable actual sin firmar. Cuando se activa, publica además `CazadorDeContrasenas-Windows-firmado`, que contiene el `.exe` y su ZIP firmado.

La configuración se basa en la acción oficial `signpath/github-action-submit-signing-request@v3` y en el artefacto de GitHub subido antes de solicitar la firma.

## Fuentes oficiales

- [SmartScreen reputation for Windows app developers](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation)
- [Code signing options for Windows app developers](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options)
- [Use SignTool to sign a file](https://learn.microsoft.com/en-us/windows/win32/seccrypto/using-signtool-to-sign-a-file)
- [Set up signing integrations to use Artifact Signing](https://learn.microsoft.com/en-us/azure/artifact-signing/how-to-signing-integrations)
