Quiero que trabajes conmigo para convertir esta aplicación PyQt6 existente en un proyecto de software profesional, mantenible, internacionalizable y distribuible para Linux, Windows y macOS.

IMPORTANTE: a partir de ahora quiero que trabajes REALMENTE sobre el proyecto, no solamente que hagas un análisis teórico.

El proyecto actual es una aplicación gráfica PyQt6 para limpiar, reconstruir y dividir textos/subtítulos SRT para traducción por lotes.

# OBJETIVOS DEL PROYECTO

Quiero transformar el proyecto para conseguir todos estos objetivos:

1. Código fuente completamente en INGLÉS:

   * nombres de clases;
   * nombres de funciones;
   * nombres de variables;
   * comentarios;
   * docstrings;
   * mensajes internos;
   * textos de interfaz NO deben quedar escritos directamente en inglés dentro del código si deben ser traducibles.

2. Internacionalización mediante Qt Linguist:

   * utilizar el sistema de traducción de Qt/PyQt6;
   * preparar el código correctamente para l10n/i18n;
   * utilizar self.tr() o el mecanismo apropiado de PyQt6/Qt;
   * generar archivos .ts;
   * incluir inicialmente el idioma español;
   * el idioma original/fuente del proyecto debe ser inglés;
   * preparar el proyecto para poder añadir posteriormente otros idiomas;
   * los archivos .ts deben ser compatibles con Qt Linguist y Qt Creator.

3. Arquitectura profesional:

   * separar claramente la interfaz gráfica de la lógica de procesamiento;
   * evitar mantener todo en un único archivo;
   * crear una estructura de proyecto Python razonable;
   * mantener el código fácil de probar;
   * evitar dependencias innecesarias;
   * mantener pathlib si es apropiado;
   * no introducir Qt classes para operaciones que Python estándar ya resuelve correctamente sin una razón técnica.

4. Debian:
   Quiero preparar el proyecto para que pueda llegar eventualmente a los repositorios oficiales de Debian y superar las revisiones necesarias para ser aceptable como paquete Debian.

   NO quiero simplemente crear un .deb que funcione.

   Quiero que investigues y tengas en cuenta las políticas y buenas prácticas relevantes de Debian, incluyendo cuando corresponda:

   * Debian Policy;
   * Python Policy;
   * Debian Python packaging practices;
   * licencias y copyright;
   * dependencias;
   * archivos instalados;
   * rutas del sistema;
   * documentación;
   * manpage si corresponde;
   * desktop entry;
   * iconos;
   * AppStream metadata si corresponde;
   * separación entre código fuente y archivos generados;
   * reproducibilidad;
   * lintian;
   * dh_python3;
   * debhelper;
   * pybuild;
   * tests;
   * archivos debian/control, rules, copyright, changelog, install, etc.;
   * cualquier otra cuestión que sea necesaria para una aplicación Python/PyQt6 destinada a Debian.

   NO afirmes que el paquete será aceptado por Debian simplemente porque lintian no encuentre errores. Quiero que distingas entre:

   * cumplir técnicamente las reglas;
   * buenas prácticas;
   * posibles problemas de revisión;
   * y la decisión final de los mantenedores de Debian.

5. Linux:
   Quiero producir:

   * paquete Debian .deb;
   * AppImage.

   El sistema principal de desarrollo es Linux.

6. Windows:
   Quiero generar un ejecutable/paquete Windows utilizando Nuitka.

   Mi objetivo es evitar el problema que tuve anteriormente con PyInstaller, donde un ejecutable generado fue marcado como sospechoso/virus por VirusTotal.

   Investiga mediante Context7 y documentación oficial de Nuitka cuál es la forma apropiada de generar una aplicación PyQt6 para Windows con Nuitka.

   No prometas que VirusTotal nunca dará falsos positivos; quiero una estrategia técnicamente razonable para minimizar problemas:

   * builds reproducibles cuando sea posible;
   * evitar empaquetar cosas innecesarias;
   * firma de código si corresponde;
   * configuración correcta de Nuitka;
   * separar claramente dependencias;
   * documentar cómo verificar el ejecutable.

7. macOS:
   Quiero intentar generar una aplicación para macOS utilizando Nuitka.

   Investiga primero si Nuitka soporta adecuadamente PyQt6 en macOS y qué requisitos tiene.

   Quiero que el sistema CI pueda producir el artefacto de macOS utilizando GitHub Actions.

   Si existe alguna limitación real de GitHub Actions, macOS, Qt, PyQt6 o Nuitka, documenta claramente esa limitación.

   Si Nuitka no resulta viable para alguna parte concreta, solamente entonces estudia PyInstaller como alternativa.

8. GitHub Actions:
   Quiero que todos los paquetes se generen automáticamente mediante GitHub Actions.

   Idealmente quiero workflows separados o una matriz claramente organizada para:

   * Linux/Debian;
   * Linux/AppImage;
   * Windows/Nuitka;
   * macOS/Nuitka.

   Quiero que los artefactos queden disponibles en GitHub Releases cuando hagamos una release.

9. Calidad:
   Quiero pruebas automatizadas para la lógica de procesamiento.

   La lógica de texto debe poder probarse sin iniciar la GUI.

   Quiero utilizar herramientas apropiadas para:

   * tests;
   * linting;
   * formatting;
   * type checking cuando sea razonable;
   * validación del paquete Debian;
   * comprobación de la estructura del proyecto.

10. Qt Linguist:
    Como tengo Qt Creator instalado en Linux, quiero que la estructura de traducciones sea cómoda para trabajar desde Qt Creator y Qt Linguist.

    Investiga la forma recomendada actualmente para trabajar con PyQt6 + Qt Linguist + archivos .ts/.qm.

    No inventes comandos ni formatos: utiliza Context7 y documentación oficial cuando sea posible.

# REGLA FUNDAMENTAL SOBRE CONTEXT7

Quiero que Context7 sea una parte real de este trabajo.

Antes de implementar una parte que dependa de una API o herramienta cuya documentación pueda haber cambiado, utiliza Context7 para consultar documentación actual.

Prioridad de fuentes:

1. documentación oficial;
2. documentación oficial del proyecto;
3. documentación de Debian cuando se trate de Debian;
4. documentación oficial de Nuitka cuando se trate de Nuitka;
5. documentación oficial de GitHub Actions cuando se trate de GitHub Actions.

NO uses Context7 para inventar información.

Cuando Context7 no tenga información suficiente, dilo claramente y utiliza una fuente oficial apropiada si está disponible.

# PROCESO DE TRABAJO

NO intentes hacer toda la transformación en una sola operación.

Trabaja por FASES.

## FASE 0 — Inventario y respaldo lógico

Primero analiza el repositorio completo.

No modifiques nada todavía.

Determina:

* archivos existentes;
* dependencias;
* estructura actual;
* punto de entrada;
* recursos;
* README;
* licencia;
* configuración Git;
* tests existentes;
* archivos de packaging existentes;
* estado de Git si es accesible.

Identifica qué información falta para preparar Debian, AppImage, Windows y macOS.

Al terminar esta fase, presenta un plan concreto de trabajo.

## FASE 1 — Arquitectura

Propón una nueva estructura de directorios.

Por ejemplo, evalúa si conviene algo parecido a:

src/
tests/
translations/
resources/
packaging/
.github/workflows/

No copies este ejemplo automáticamente.

Decide la estructura basándote en buenas prácticas actuales para Python/PyQt6 y en las necesidades de Debian.

Antes de implementarla, consulta Context7/documentación oficial cuando sea necesario.

## FASE 2 — Refactorización

Divide el actual archivo monolítico de forma razonable.

La lógica de procesamiento de texto debe quedar separada de la GUI.

La aplicación debe seguir funcionando exactamente igual.

No cambies el comportamiento funcional sin explicármelo.

Haz cambios pequeños y verificables.

Después de cada cambio importante:

* ejecuta tests;
* ejecuta la aplicación cuando sea apropiado;
* comprueba imports;
* comprueba que no se hayan roto funcionalidades.

## FASE 3 — Código en inglés + internacionalización

Convierte el código fuente a inglés.

Todos los textos visibles al usuario deben quedar preparados para traducción.

Después:

* configura Qt Linguist;
* genera el .ts para español;
* traduce inicialmente al español;
* genera los recursos .qm cuando corresponda;
* establece español como idioma inicial disponible/seleccionable según la arquitectura que diseñes.

Quiero que el código fuente permanezca en inglés mientras que la traducción española esté en el archivo .ts.

NO pongas traducciones españolas directamente en el código fuente.

## FASE 4 — Tests

Crea tests para la lógica de procesamiento.

Cubre especialmente:

* limpieza de SRT;
* timestamps;
* índices;
* diálogos;
* reconstrucción de párrafos;
* división por palabras;
* división por frases;
* división por cláusulas;
* unión de archivos;
* casos límite;
* texto vacío;
* archivos grandes cuando sea razonable.

No dependas de la GUI para probar la lógica.

## FASE 5 — Packaging Linux/Debian

Investiga profundamente los requisitos actuales de Debian para este tipo de aplicación.

Quiero que prepares un paquete Debian real, no simplemente un archivo generado artesanalmente.

Evalúa:

* debhelper;
* dh-sequence-python3;
* pybuild;
* dependencias Debian;
* instalación bajo /usr;
* Python modules;
* desktop file;
* icon;
* AppStream metadata;
* copyright;
* changelog;
* tests;
* lintian;
* reproducible builds;
* source package;
* binary package.

Quiero que distingas claramente qué cosas son necesarias, recomendadas y opcionales.

## FASE 6 — AppImage

Investiga la estrategia apropiada para generar un AppImage de una aplicación PyQt6.

El AppImage debe ser independiente de la estructura de desarrollo.

Evita incluir archivos innecesarios.

Comprueba que pueda ejecutarse en una distribución Linux compatible.

## FASE 7 — Windows + Nuitka

Prepara la compilación Windows utilizando Nuitka.

Investiga:

* modo apropiado para PyQt6;
* standalone/onefile;
* plugins;
* Qt translations;
* icon;
* recursos;
* DLLs;
* metadata;
* versión;
* creación del artefacto final.

Prioriza una configuración que sea razonablemente transparente y fácil de analizar, en lugar de utilizar técnicas de empaquetado innecesariamente complejas.

Documenta también cómo reducir falsos positivos antivirus, sin afirmar que puedan eliminarse completamente.

## FASE 8 — macOS + Nuitka

Investiga primero los requisitos actuales.

Determina:

* runner de GitHub Actions necesario;
* versión de Python;
* Qt/PyQt6;
* Nuitka;
* creación del .app;
* firma;
* notarización;
* distribución.

Si alguna parte no puede hacerse correctamente sin certificados o credenciales de Apple, indícalo claramente.

## FASE 9 — GitHub Actions

Crea workflows reproducibles.

Quiero que las acciones:

* instalen las dependencias;
* ejecuten tests;
* construyan los paquetes;
* validen los artefactos;
* los publiquen como artifacts;
* y, cuando hagamos una release, puedan adjuntarlos a GitHub Release.

No almacenes claves API ni secretos dentro del repositorio.

## FASE 10 — Documentación

Actualiza el README para explicar:

* qué hace el programa;
* instalación en Debian/Ubuntu;
* ejecución desde código fuente;
* traducciones;
* desarrollo;
* tests;
* construcción Debian;
* construcción AppImage;
* construcción Windows;
* construcción macOS;
* GitHub Actions;
* cómo añadir nuevas traducciones;
* cómo crear una release.

También crea documentación específica para mantenedores/desarrolladores si hace falta.

# REGLAS DE SEGURIDAD DURANTE EL TRABAJO

Puedes modificar archivos del proyecto cuando lleguemos a una fase que explícitamente requiera modificaciones.

Pero:

* no elimines archivos importantes sin explicarlo;
* no sobrescribas trabajo mío sin advertencia;
* no cambies funcionalidades por iniciativa propia;
* no añadas dependencias innecesarias;
* no introduzcas frameworks pesados;
* no descargues binarios de fuentes desconocidas;
* no incluyas claves API;
* no incluyas información privada;
* no hagas commits ni pushes a GitHub salvo que te lo solicite explícitamente.

# ANTES DE CADA FASE

Explícame brevemente:

1. qué vas a cambiar;
2. por qué;
3. qué documentación oficial necesitas consultar mediante Context7;
4. qué archivos vas a crear/modificar.

# DESPUÉS DE CADA FASE

Ejecuta las comprobaciones apropiadas y dame:

* archivos modificados;
* archivos creados;
* tests ejecutados;
* resultado de los tests;
* problemas encontrados;
* decisiones técnicas;
* qué queda pendiente.

# IMPORTANTE SOBRE DEBIAN

No quiero que optimices el proyecto simplemente para "hacer que lintian pase".

Quiero que lo prepares pensando en una eventual revisión humana por mantenedores Debian.

Cuando hagas una elección relacionada con Debian, explica:

* qué política/práctica la motiva;
* qué problema evita;
* y si es un requisito obligatorio o una recomendación.

# IMPORTANTE SOBRE VERSIONES

No asumas versiones actuales de PyQt6, Qt, Python, Nuitka, Debian, GitHub Actions o cualquier otra herramienta.

Cuando la versión importe, consulta documentación actual mediante Context7 o documentación oficial.

# PRIMERA ACCIÓN

NO empieces modificando archivos inmediatamente.

Primero realiza la FASE 0:

1. inspecciona el repositorio completo;
2. lee README y archivos de configuración;
3. identifica dependencias;
4. identifica la licencia;
5. identifica cómo se ejecuta actualmente;
6. identifica cualquier problema de arquitectura o packaging;
7. determina qué información falta;
8. consulta Context7 solamente donde sea necesario para comprender las tecnologías actuales;
9. presenta un plan detallado de las fases siguientes.

Después de presentar ese plan, espera mi confirmación antes de comenzar la FASE 1.
