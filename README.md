![YANKARDEV · Backend Developer. Un camión recorre una carretera que se convierte en un circuito.](./yankardev.png)

# Hola, soy Yancarlos Calderón 👋

**Desarrollador web con enfoque en backend** · Trujillo, Perú

Construyo APIs REST con **Java y Spring Boot** y aplicaciones web con **C# y .NET**. Completé los seis ciclos de **Computación e Informática en Cibertec**. En mis proyectos he diseñado bases de datos, conectado microservicios con RabbitMQ y automatizado pruebas con JUnit y Mockito.

Después de más de diez años en el transporte de carga pesada, hoy desarrollo herramientas para resolver problemas que conozco de primera mano. En **SisTransp** creé un módulo para registrar los galones de combustible y el costo de cada abastecimiento por viaje. En **SITRAC 360** trabajé con mi equipo para que el sistema valide la disponibilidad de conductores y unidades antes de confirmar un viaje.

![Terminal de YankarDev. Programo APIs, automatizo pruebas y comparto lo que aprendo.](./media/terminal.svg)

## [SITRAC 360](https://github.com/yankardev/sitrac360) · Programación de viajes

**¿Qué pasa si intentan asignar un segundo viaje a un conductor ocupado?**

[![Ejemplo de SITRAC 360. Una solicitud POST a /api/programaciones devuelve 409 Conflict si el conductor ya tiene una programación activa.](./programacion.svg)](https://github.com/yankardev/sitrac360/blob/master/programacion-service/src/main/java/com/yankardev/sitrac/programacion/infrastructure/adapter/in/rest/ProgramacionController.java)

El servicio revisa la disponibilidad antes de guardar el viaje. Si el conductor ya tiene una programación activa, la API responde con `409 Conflict`. La prueba con **JUnit y Mockito** comprueba el mensaje de error y verifica que el sistema no guarde la segunda asignación ni envíe notificaciones.

[Ver la validación](https://github.com/yankardev/sitrac360/blob/master/programacion-service/src/main/java/com/yankardev/sitrac/programacion/application/service/ProgramacionService.java#L217-L249) · [Ver la respuesta HTTP](https://github.com/yankardev/sitrac360/blob/master/programacion-service/src/main/java/com/yankardev/sitrac/programacion/infrastructure/adapter/in/rest/ApiExceptionHandler.java) · [Ver la prueba](https://github.com/yankardev/sitrac360/blob/master/programacion-service/src/test/java/com/yankardev/sitrac/programacion/application/service/ProgramacionServiceTest.java#L35-L55)

## Otros proyectos

| Proyecto | Qué resuelve | Ejemplo de código |
| --- | --- | --- |
| [SisTransp](https://github.com/yankardev/SisTransp) | Registra los galones y el precio de cada abastecimiento por viaje. | [C# y SQL Server](https://github.com/yankardev/SisTransp/blob/master/SisTransp.Infraestructura/Repositorios/CombustibleRepositorio.cs) |
| [SIGIP](https://github.com/yankardev/SIGIP) | Evita duplicar notificaciones si recibe otra vez el mismo evento de pedido. | [Spring Boot y RabbitMQ](https://github.com/yankardev/SIGIP/blob/main/backend/notification-service/src/main/java/pe/edu/cibertec/sigip/notificationservice/service/NotificacionService.java) |
| [Clinexa](https://github.com/yankardev/clinexa) | Distingue una cita confirmada de un horario retenido durante el pago. | [Pruebas con JUnit](https://github.com/yankardev/clinexa/blob/main/src/test/java/pe/clinexa/ReglaHorarioTest.java) |

## Tecnologías que uso

![Java 21, Spring Boot, C#, ASP.NET MVC, JUnit, MySQL, SQL Server, RabbitMQ, Docker y Git.](./media/tecnologias.svg)

## Mi actividad en GitHub

[![Contribuciones de los últimos 365 días, rachas y lenguajes principales. Una serpiente verde recorre los días con actividad.](https://raw.githubusercontent.com/yankardev/yankardev/actividad/actividad.svg)](https://github.com/yankardev/yankardev/blob/actividad/actividad.svg)

<details>
<summary>Cómo se calculan las cifras</summary>

El calendario muestra mis contribuciones públicas de los últimos 365 días según GitHub. Una racha cuenta los días consecutivos con actividad. Si hoy todavía no he contribuido, conservo la racha de ayer hasta que termine el día.

La gráfica agrupa mis repositorios públicos por su lenguaje principal. Cada proyecto cuenta una vez. Excluyo las copias de otros repositorios (*forks*), este perfil y los proyectos sin lenguaje identificado.

[Ver cómo genero el gráfico](./scripts/actividad.py) · [Ver las actualizaciones diarias](https://github.com/yankardev/yankardev/actions/workflows/perfil.yml)

</details>

## Por qué comparto mis proyectos

Más de una vez, un ejemplo bien explicado me ayudó a entender algo que no me salía al programar. Por eso comparto aquí lo que aprendo al desarrollar aplicaciones web, desde cómo planteo un problema hasta cómo pruebo la solución. Ojalá encuentres en mi código una idea que te sirva para tu propio proyecto.
